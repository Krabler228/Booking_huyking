from django.urls import path
from . import views, admin

urlpatterns = [
    path('room/create', views.create_room, name='create_room'),
    path('rooms/delete', views.delete_room, name='delete_room'),
    path('rooms/list', views.list_rooms, name='list_roms'),

    path('booking/create', views.create_booking, name='create_booking'),
    path('booking/delete', views.delete_booking, name='delete_booking'),
    path('booking/list', views.list_bookings, name='list_bookings'),

]

