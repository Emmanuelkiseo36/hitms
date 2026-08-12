class AuditMiddleware:
    """Capture request IP for audit context."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.audit_ip = request.META.get('REMOTE_ADDR')
        return self.get_response(request)
