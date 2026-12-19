"""Интеграционный тест book_room на реальной базе PostgreSQL."""

from datetime import datetime

import pytest

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room

pytestmark = pytest.mark.integration


def test_book_room_persists_booking_in_database(db_session) -> None:
    room = Room(name="Тестовая комната", capacity=4)
    db_session.add(room)
    db_session.flush()

    rooms = RoomRepository(db_session)
    bookings = BookingRepository(db_session)
    start = datetime(2030, 1, 15, 10, 0)
    end = datetime(2030, 1, 15, 11, 0)

    created = book_room(room.id, "Анна", start, end, rooms, bookings)
    db_session.flush()
    db_session.expire_all()

    stored = db_session.get(Booking, created.id)
    assert stored is not None
    assert stored.room_id == room.id
    assert stored.organizer == "Анна"
    assert stored.start_time == start
    assert stored.end_time == end
