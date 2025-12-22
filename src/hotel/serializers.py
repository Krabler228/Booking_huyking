from rest_framework import serializers
from .models import Room, Booking


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ["id", "description", "price", "created_at"]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["id", "room", "date_start", "date_end", "created_at"]

    def validate(self, attrs):
        room = attrs["room"]
        date_start = attrs["date_start"]
        date_end = attrs["date_end"]

        if date_start > date_end:
            raise serializers.ValidationError("date_start не может быть позже date_end")
        overlaps = Booking.objects.filter(
            room=room,
            date_start__lte=date_start,
            date_end__gte=date_end,
        ).exists()
        if overlaps:
            raise serializers.ValidationError(
                "Даты уже заняты для этого номера. Попробуйте выбрать другой номер или поменять дату."
            )
        return attrs


class RoomListParamsSerializer(serializers.Serializer):
    sort_by = serializers.ChoiceField(
        choices=["price", "created_at"],
        default="created_at",
    )
    order = serializers.ChoiceField(
        choices=["asc", "desc"],
        default="asc",
    )
