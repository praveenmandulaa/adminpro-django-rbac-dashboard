from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .service import notify_user
from apps.audit.service import current

@receiver(pre_save, dispatch_uid='notifications.account.before')
def before(sender, instance, using, raw=False, **kwargs):
    if raw or getattr(getattr(sender,'_meta',None),'label_lower','') != 'accounts.user': return
    instance._notification_old = sender.objects.using(using).filter(pk=instance.pk).values('role','is_active').first() if instance.pk else None

@receiver(post_save, dispatch_uid='notifications.changes')
def changed(sender, instance, created, using, raw=False, **kwargs):
    if raw: return
    label = getattr(getattr(sender,'_meta',None),'label_lower','')
    if label == 'accounts.user':
        old = getattr(instance,'_notification_old',None)
        if created or (old and old != sender.objects.using(using).filter(pk=instance.pk).values('role','is_active').first()):
            notify_user(instance,'Account created' if created else 'Account access updated',kind='account',using=using)
    elif label in ('business.department','business.employee','business.project'):
        request = current.get()
        actor = getattr(request,'user',None)
        if getattr(actor,'is_authenticated',False):
            notify_user(actor, label.split('.')[-1].title() + (' created' if created else ' saved'),kind='business',using=using)
