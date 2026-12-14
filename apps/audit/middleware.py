import uuid
from .service import current, record

class AuditMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        request.audit_id = uuid.uuid4().hex
        request.audit_channel = 'api' if request.path.startswith('/api/') else 'web'
        token = current.set(request)
        try:
            response = self.get_response(request)
            match = request.resolver_match
            if match and not request.path.startswith('/audit/') and (request.method not in ('GET','HEAD','OPTIONS') or response.status_code in (401,403)):
                record('DENIED' if response.status_code in (401,403) else 'REQUEST', target=match.view_name, status=response.status_code)
            return response
        finally:
            current.reset(token)
