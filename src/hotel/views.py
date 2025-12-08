from rest_framework.decorators import api_view
from rest_framework.response import Response



@api_view(['POST'])
def create_room(request):
    return Response({'message': 'заглушка: создание номера'})

@api_view(['DELETE'])
def delete_room(request):
    return Response({'message': 'заглушка: удаление номера'})

@api_view(['GET'])
def list_room(request):
    return Response({'message': 'заглушка: список номеров'})

@api_view(['POST'])
def create_booking(request):
    return Response({'message': 'заглушка: создание брони'})


@api_view(['DELETE'])
def delete_booking(request):
    return Response({'message': 'заглушка: удаление брони'})


@api_view(['GET'])
def list_bookings(request):
    return Response({'message': 'заглушка: список броней номера'})