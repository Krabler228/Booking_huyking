from django.urls import path
from . import views

urlpatterns = [
    path("room/create", views.create_room, name="create_room"),
    path("rooms/delete/<int:room_id>", views.delete_room, name="delete_room"),
    path("rooms/list", views.list_rooms, name="list_rooms"),
    path("booking/create", views.create_booking, name="create_booking"),
    path(
        "booking/delete/<int:booking_id>", views.delete_booking, name="delete_booking"
    ),
    path("booking/list/<int:room_id>", views.list_bookings, name="list_bookings"),
]
