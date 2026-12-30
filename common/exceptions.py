from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF error responses in a consistent JSON envelope."""
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            'success': False,
            'status_code': response.status_code,
            'errors': response.data,
        }
    return response
