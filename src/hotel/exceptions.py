from pyexpat.errors import messages
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:

        message = 'Request error'

        if isinstance(exc, ValidationError):
            message = 'Validation Error'
        elif response.status_code == status.HTTP_404_NOT_FOUND:
            message = 'Not Found'
        elif response.status_code == status.HTTP_403_FORBIDDEN:
            message = 'Forbidden'
        elif response.status_code == status.HTTP_401_UNAUTHORIZED:
            message = 'Unauthorized'

        data = {
            'success': False,
            'message': message,
        }

        if response.data:
            data['errors'] = response.data

        response.data = data
        return response
    return Response(
        {
            'success': False,
            'message': 'Internal Server Error',
            'errors': {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
