from django.conf import settings
from django.db import models

class ProfilePreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile_preference')
    theme = models.CharField(max_length=5, choices=[('light','Light'),('dark','Dark')], default='light')

class LoginEvent(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='login_events')
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    class Meta:
        ordering = ['-timestamp', '-pk']
