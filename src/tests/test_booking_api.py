import datetime
import pytest
from django.urls import reverse
from rest_framework import status

from hotel.models import Booking

pytestmark = pytest.mark.django_db


def test_create_booking_success(api_client, room):
    url = reverse("create_booking")
    payload = {
        "room": room.id,
        "date_start": "2027-01-01",
        "date_end": "2027-01-05",
    }

    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert "booking_id" in response.data
    assert Booking.objects.filter(id=response.data["booking_id"]).exists()


def test_create_booking_date_start_after_end(api_client, room):
    url = reverse("create_booking")
    payload = {
        "room": room.id,
        "date_start": "2027-01-10",
        "date_end": "2027-01-05",
    }

    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "date_start" in str(response.data) or "не может быть позже" in str(
        response.data
    )


def test_create_booking_overlap_fails(api_client, room):
    Booking.objects.create(
        room=room,
        date_start=datetime.date(2027, 1, 1),
        date_end=datetime.date(2027, 1, 5),
    )

    url = reverse("create_booking")
    payload = {
        "room": room.id,
        "date_start": "2027-01-03",
        "date_end": "2027-01-07",
    }

    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Даты уже заняты" in str(response.data)


def test_delete_booking_success(api_client, booking):
    url = reverse("delete_booking", kwargs={"booking_id": booking.id})
    response = api_client.delete(url)

    assert response.status_code == status.HTTP_200_OK
    assert not Booking.objects.filter(id=booking.id).exists()


def test_delete_booking_not_found(api_client):
    url = reverse("delete_booking", kwargs={"booking_id": 999999})
    response = api_client.delete(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_list_bookings_for_room(api_client, room):
    b1 = Booking.objects.create(
        room=room,
        date_start=datetime.date(2027, 1, 10),
        date_end=datetime.date(2027, 1, 12),
    )
    b2 = Booking.objects.create(
        room=room,
        date_start=datetime.date(2027, 1, 5),
        date_end=datetime.date(2027, 1, 7),
    )

    url = reverse("list_bookings", kwargs={"room_id": room.id})
    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    ids = [booking["id"] for booking in response.data["bookings"]]
    assert ids == [b2.id, b1.id]
