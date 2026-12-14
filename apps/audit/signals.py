from django.db.models.signals import pre_save, post_save, pre_delete, post_delete, m2m_changed
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from .service import record

FIELDS = {'accounts.user': ('role','is_active','is_staff','is_superuser'), 'auth.group': ('name',), 'business.department': ('name','code','is_active'), 'business.employee': ('department_id','is_active','joining_date','designation'), 'business.project': ('name','status','progress','start_date','end_date'), 'business.projectassignment': ('project_id','employee_id')}
def snapshot(obj):
    return {k: str(getattr(obj,k)) if getattr(obj,k) is not None else None for k in FIELDS[obj._meta.label_lower]}

@receiver(pre_save, dispatch_uid='audit.pre_save')
def before_save(sender, instance, using, raw=False, **kwargs):
    if raw or getattr(getattr(sender,'_meta',None),'label_lower',None) not in FIELDS: return
    old = sender._base_manager.using(using).filter(pk=instance.pk).first() if instance.pk else None
    instance._audit_before = snapshot(old) if old else {}

@receiver(post_save, dispatch_uid='audit.post_save')
def after_save(sender, instance, created, using, raw=False, **kwargs):
    if raw or getattr(getattr(sender,'_meta',None),'label_lower',None) not in FIELDS: return
    old = getattr(instance,'_audit_before',{})
    actual = sender._base_manager.using(using).get(pk=instance.pk)
    new = snapshot(actual)
    if created or old != new:
        record('CREATE' if created else 'UPDATE',sender._meta.label_lower,instance.pk,old,new,using=using)

@receiver(post_delete, dispatch_uid='audit.delete')
def deleted(sender, instance, using, **kwargs):
    if getattr(getattr(sender,'_meta',None),'label_lower',None) in FIELDS:
        record('DELETE',sender._meta.label_lower,instance.pk,snapshot(instance),using=using)

@receiver(m2m_changed, dispatch_uid='audit.m2m')
def memberships(sender, instance, action, reverse, model, pk_set, using, **kwargs):
    from django.contrib.auth import get_user_model
    from django.contrib.auth.models import Group
    User = get_user_model()
    mapping = {User.groups.through:'user.groups', User.user_permissions.through:'user.permissions', Group.permissions.through:'group.permissions'}
    if sender not in mapping: return
    if action == 'pre_clear':
        field = next(f for f in sender._meta.fields if f.is_relation and f.related_model == type(instance)) if type(instance) != model else None
        if field:
            other = next(f for f in sender._meta.fields if f.is_relation and f != field)
            instance._audit_clear = list(sender.objects.using(using).filter(**{field.attname:instance.pk}).values_list(other.attname,flat=True))
    if action in ('post_add','post_remove','post_clear'):
        ids = sorted(pk_set or []) if action != 'post_clear' else getattr(instance,'_audit_clear',[])
        record({'post_add':'ASSIGN','post_remove':'REVOKE','post_clear':'CLEAR'}[action],mapping[sender],instance.pk,after={'related_ids':ids,'reverse':reverse,'instance_model':instance._meta.label_lower},using=using)

@receiver(user_logged_in, dispatch_uid='audit.login')
def login(sender, request, user, **kwargs): record('LOGIN','authentication',actor=user)
@receiver(user_logged_out, dispatch_uid='audit.logout')
def logout(sender, request, user, **kwargs): record('LOGOUT','authentication',actor=user)
@receiver(user_login_failed, dispatch_uid='audit.failed')
def failed(sender, credentials, request, **kwargs): record('LOGIN_FAILED','authentication')
