from django.contrib.auth import get_user_model
from .models import Notification

def notify_user(user, title, message='', kind='system', priority='normal', using='default'):
    return Notification.objects.using(using).create(recipient_id=user.pk, title=title, message=message, kind=kind, priority=priority)

def notify_role(role, title, message='', kind='system', priority='normal', using='default'):
    users = get_user_model().objects.using(using).filter(role=role,is_active=True)
    return Notification.objects.using(using).bulk_create([Notification(recipient_id=u.pk,title=title,message=message,kind=kind,priority=priority) for u in users.iterator()],batch_size=500)
