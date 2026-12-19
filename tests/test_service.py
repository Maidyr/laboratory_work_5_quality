"""Доменные тесты book_room (без базы данных и Docker)."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room

pytestmark = pytest.mark.unit

DAY = (2030, 1, 15)


def dt(hour: int, minute: int = 0) -> datetime:
    return datetime(*DAY, hour, minute)


def test_successful_booking_appears_in_added(fake_rooms, fake_bookings) -> None:
    booking = book_room(
        1,
        "Анна",
        dt(10),
        dt(11),
        fake_rooms,
        fake_bookings,
    )

    assert booking in fake_bookings.added
    assert booking.room_id == 1
    assert booking.organizer == "Анна"
    assert booking.start_time == dt(10)
    assert booking.end_time == dt(11)


def test_missing_room_raises_lookup_error(fake_rooms, fake_bookings) -> None:
    before = list(fake_bookings.added)

    with pytest.raises(LookupError):
        book_room(999, "Анна", dt(10), dt(11), fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (dt(11), dt(10)),  # начало позже конца
        (dt(10), dt(10)),  # нулевая длительность
    ],
)
def test_start_not_before_end_raises_value_error(
    fake_rooms, fake_bookings, start, end
) -> None:
    before = list(fake_bookings.added)

    with pytest.raises(ValueError):
        book_room(1, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.parametrize(
    ("start", "end", "should_succeed"),
    [
        # Соседние интервалы не пересекаются: границы [start, end) допустимы.
        (dt(9), dt(10), True),
        (dt(11), dt(12), True),
        # Частичные пересечения.
        (dt(10, 30), dt(11, 30), False),
        (dt(9, 30), dt(10, 30), False),
        # Точное совпадение.
        (dt(10), dt(11), False),
        # Один интервал полностью содержит другой.
        (dt(9), dt(12), False),
        (dt(10, 15), dt(10, 45), False),
    ],
)
def test_booking_boundaries(fake_rooms, fake_bookings, start, end, should_succeed) -> None:
    fake_bookings.added.append(
        Booking(
            id=1,
            room_id=1,
            organizer="Занято",
            start_time=dt(10),
            end_time=dt(11),
        )
    )
    before = list(fake_bookings.added)

    if should_succeed:
        booking = book_room(1, "Анна", start, end, fake_rooms, fake_bookings)
        assert booking in fake_bookings.added
        assert len(fake_bookings.added) == len(before) + 1
    else:
        with pytest.raises(ValueError):
            book_room(1, "Анна", start, end, fake_rooms, fake_bookings)
        # В негативном случае список броней не изменился.
        assert fake_bookings.added == before
