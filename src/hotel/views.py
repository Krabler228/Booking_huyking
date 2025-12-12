from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from drf_spectacular.utils import extend_schema
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import Room, Booking
from .serializers import RoomSerializer, BookingSerializer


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
    sort_by = request.query_params.get("sort_by", "created_at")
    order = request.query_params.get("order", "asc").lower()

    valid_sort_friends = ["price", "created_at"]
    if sort_by not in valid_sort_friends:
        raise ValidationError(
            f"Неверное поле сортировки. Допустимые: {valid_sort_friends}"
        )

    order_direction = "" if order == "asc" else "-"
    queryset = Room.objects.order_by(f"{order_direction}{sort_by}")
    serializer = RoomSerializer(queryset, many=True)
    return Response({"rooms": serializer.data}, status=status.HTTP_200_OK)


@extend_schema(
    request=BookingSerializer,
    responses={"201": BookingSerializer},
)
@api_view(["POST"])
def create_booking(request):
    serializer = BookingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    room = serializer.validated_data["room"]
    date_start = serializer.validated_data["date_start"]
    date_end = serializer.validated_data["date_end"]

    if date_start > date_end:
        raise ValidationError("date_start не может быть позже date_end долбоеб")

    overlaps = Booking.objects.filter(
        room=room,
        date_start__lte=date_end,
        date_end__gte=date_start,
    ).exists()

    if overlaps:
        raise ValidationError(
            "Даты уже заняты для этого номера. Могу предложить сходить нахуй или другой номер поискать или другую дату выбрать)"
        )

    with transaction.atomic():
        booking = Booking.objects.create(
            room=room,
            date_start=date_start,
            date_end=date_end,
        )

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
        {"message": "Бронь удалена успешно. Чао-какао пидар."},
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
