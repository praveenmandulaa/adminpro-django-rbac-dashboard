from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .profile_models import LoginEvent

@receiver(user_logged_in, dispatch_uid='accounts.profile.login_event')
def record_login(sender, request, user, **kwargs):
    LoginEvent.objects.create(user=user)
