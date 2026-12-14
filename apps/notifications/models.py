from django.conf import settings
from django.db import models

class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=160)
    message = models.TextField(blank=True)
    kind = models.CharField(max_length=20, choices=[('account','Account'),('business','Business'),('system','System')], default='system')
    priority = models.CharField(max_length=10, choices=[('normal','Normal'),('high','High')], default='normal')
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at','-pk']
        indexes = [models.Index(fields=['recipient','read_at','-created_at'])]
