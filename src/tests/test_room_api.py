import datetime
import pytest
from django.urls import reverse
from rest_framework import status

from hotel.models import Room, Booking

pytestmark = pytest.mark.django_db


def test_delete_room_with_bookings(api_client, room):
    Booking.objects.create(
        room=room,
        date_start=datetime.datetime(2027, 1, 1),
        date_end=datetime.datetime(2027, 1, 5),
    )
    Booking.objects.create(
        room=room,
        date_start=datetime.datetime(2027, 2, 1),
        date_end=datetime.datetime(2027, 2, 5),
    )

    url = reverse("delete_room", kwargs={"room_id": room.id})
    response = api_client.delete(url)

    assert response.status_code == status.HTTP_200_OK
    assert not Room.objects.filter(id=room.id).exists()
    assert not Booking.objects.filter(room=room).exists()


def test_list_rooms(api_client):
    url = reverse("delete_room", kwargs={"room_id": 999999})
    response = api_client.delete(url)
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_list_rooms_default_sort(api_client):
    r1 = Room.objects.create(description="First", price=100)
    r2 = Room.objects.create(description="Second", price=200)

    url = reverse("list_rooms")
    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    ids = [room["id"] for room in response.data["rooms"]]
    assert ids == [r1.id, r2.id]


def test_list_rooms_sort_by_price_desc(api_client):
    cheap = Room.objects.create(description="Cheap", price=100)
    expensive = Room.objects.create(description="Expensive", price=1000)

    url = reverse("list_rooms")
    response = api_client.get(url, {"sort_by": "price", "order": "desc"})

    assert response.status_code == status.HTTP_200_OK
    ids = [room["id"] for room in response.data["rooms"]]
    assert ids == [expensive.id, cheap.id]


def test_list_rooms_invalid_sort_field(api_client):
    url = reverse("list_rooms")
    response = api_client.get(url, {"sort_by": "invalid_field"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Неверное поле сортировки" in str(response.data)
