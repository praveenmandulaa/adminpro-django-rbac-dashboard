from django.test import TestCase
from django.db import transaction
from apps.business.models import Department
from .models import AuditLog
from django.urls import reverse

class AuditTests(TestCase):
    def test_create_update_delete(self):
        d=Department.objects.create(name='Audit test',code='AUD')
        d.is_active=False; d.save(); pk=d.pk; d.delete()
        logs=AuditLog.objects.filter(target='business.department',object_id=str(pk))
        self.assertEqual(set(logs.values_list('action',flat=True)),{'CREATE','UPDATE','DELETE'})
        self.assertEqual(logs.get(action='UPDATE').after['is_active'],'False')
    def test_rollback(self):
        try:
            with transaction.atomic():
                Department.objects.create(name='Rollback',code='RB')
                raise ValueError()
        except ValueError: pass
        self.assertFalse(AuditLog.objects.filter(target='business.department').exists())
    def test_anonymous(self):
        self.assertEqual(self.client.get(reverse('audit:index')).status_code,302)
    def test_no_description(self):
        Department.objects.create(name='Private',code='PR',description='secret text')
        self.assertNotIn('secret text',str(AuditLog.objects.get(target='business.department').after))
