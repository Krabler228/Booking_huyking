import pytest
import datetime
from rest_framework.test import APIClient
from hotel.models import Room, Booking


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def room():
    return Room.objects.create(description="Test room", price=1000)


@pytest.fixture
def booking(room):
    return Booking.objects.create(
        room=room,
        date_start=datetime.datetime(2026, 1, 1),
        date_end=datetime.datetime(2026, 1, 5),
    )
