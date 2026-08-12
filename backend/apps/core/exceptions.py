from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        if isinstance(exc, ValidationError):
            response.data = {
                'error': 'validation_error',
                'message': 'Validation failed.',
                'details': response.data,
            }
        elif response.status_code == 403:
            response.data = {
                'error': 'forbidden',
                'message': 'You do not have permission to perform this action.',
            }
        elif response.status_code == 401:
            response.data = {
                'error': 'unauthorized',
                'message': 'Authentication credentials were not provided or are invalid.',
            }
        elif response.status_code == 404:
            response.data = {
                'error': 'not_found',
                'message': 'The requested resource was not found.',
            }
    return response
