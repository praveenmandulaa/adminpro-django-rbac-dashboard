from contextvars import ContextVar
from django.db import transaction
from .models import AuditLog
current = ContextVar('audit_request', default=None)

def record(action, target='', object_id='', before=None, after=None, status=None, actor=None, using='default'):
    req = current.get()
    user = actor if actor is not None else getattr(req, 'user', None)
    identity = str(user.pk) if getattr(user, 'is_authenticated', False) else ''
    AuditLog.objects.using(using).create(actor=identity, action=action, target=target[:100], object_id=str(object_id)[:64], before=before or {}, after=after or {}, status=status, request_id=getattr(req,'audit_id',''), channel=getattr(req,'audit_channel',''))
