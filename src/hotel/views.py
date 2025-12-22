from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from drf_spectacular.utils import extend_schema
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import Room, Booking
from .serializers import RoomSerializer, BookingSerializer, RoomListParamsSerializer


@extend_schema(
    request=RoomSerializer,
    responses={"201": RoomSerializer},
)
@api_view(["POST"])
def create_room(request):
    serializer = RoomSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    with transaction.atomic():
        room = serializer.save()
    return Response(
        {"message": "Номер создан успешно", "room_id": room.id},
        status=status.HTTP_201_CREATED,
    )


@extend_schema(
    responses={"200": None},
)
@api_view(["DELETE"])
def delete_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    with transaction.atomic():
        deleted_count = room.bookings.count()
        room.delete()
    return Response(
        {"message": f"Номер и {deleted_count} броней удалены"},
        status=status.HTTP_200_OK,
    )


@extend_schema(parameters=[])
@api_view(["GET"])
def list_rooms(request):
    params_serializer = RoomListParamsSerializer(data=request.query_params)
    params_serializer.is_valid(raize_exception=True)
    sort_by = params_serializer.validated_data["sort_by"]
    order = params_serializer.validated_data["order"]

    order_direction = "" if order == "asc" else "-"
    queryset = Room.objects.order_by(f"{order_direction}{sort_by}")

    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoomSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@extend_schema(
    request=BookingSerializer,
    responses={"201": BookingSerializer},
)
@api_view(["POST"])
def create_booking(request):
    serializer = BookingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
        booking = serializer.save()
    return Response(
        {"message": "Бронь успешно создана. Ждем вас!", "booking_id": booking.id},
        status=status.HTTP_201_CREATED,
    )


@extend_schema(
    responses={"200": None},
)
@api_view(["DELETE"])
def delete_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    with transaction.atomic():
        booking.delete()
    return Response(
        {"message": "Бронь удалена успешно. Чао-какао."},
        status=status.HTTP_200_OK,
    )


@extend_schema(
    responses=BookingSerializer(many=True),
)
@api_view(["GET"])
def list_bookings(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    gueryset = room.bookings.order_by("date_start")
    serializer = BookingSerializer(gueryset, many=True)
    return Response({"bookings": serializer.data}, status=status.HTTP_200_OK)
