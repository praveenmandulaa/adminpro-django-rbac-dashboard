from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Notification
from .service import notify_user, notify_role

class NotificationTests(TestCase):
    def setUp(self):
        User=get_user_model()
        self.a=User.objects.create_user(username='notify_a',email='notify_a@example.com',password='TestPassword123!',role='USER')
        self.b=User.objects.create_user(username='notify_b',email='notify_b@example.com',password='TestPassword123!',role='USER')
        self.item=notify_user(self.a,'Private notification')
        self.client.force_login(self.a)
    def test_account_created(self):
        self.assertTrue(Notification.objects.filter(recipient=self.a,title='Account created').exists())
    def test_role(self):
        notify_role('USER','Role message')
        self.assertEqual(Notification.objects.filter(title='Role message').count(),2)
    def test_list(self):
        notify_user(self.b,'Other private message')
        response=self.client.get(reverse('notifications:index'))
        self.assertContains(response,'Private notification')
        self.assertNotContains(response,'Other private message')
    def test_feed(self):
        self.assertEqual(self.client.get(reverse('notifications:feed')).json()['unread'],2)
    def test_state(self):
        url=reverse('notifications:state',args=[self.item.pk])
        self.assertEqual(self.client.get(url).status_code,405)
        self.client.post(url,{'state':'read'}); self.item.refresh_from_db(); self.assertIsNotNone(self.item.read_at)
        self.client.post(url,{'state':'unread'}); self.item.refresh_from_db(); self.assertIsNone(self.item.read_at)
    def test_other_owner(self):
        self.client.force_login(self.b)
        self.assertEqual(self.client.post(reverse('notifications:state',args=[self.item.pk])).status_code,404)
    def test_all_read(self):
        self.client.post(reverse('notifications:all_read'))
        self.assertFalse(Notification.objects.filter(recipient=self.a,read_at__isnull=True).exists())
        self.assertTrue(Notification.objects.filter(recipient=self.b,read_at__isnull=True).exists())
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.a)
        self.assertEqual(c.post(reverse('notifications:all_read')).status_code,403)
    def test_anonymous(self):
        self.client.logout(); self.assertEqual(self.client.get(reverse('notifications:index')).status_code,302)
    def test_api(self):
        from rest_framework.test import APIClient
        c=APIClient(); c.force_authenticate(self.a)
        self.assertEqual(c.get('/api/v1/notifications/').status_code,200)
        c.force_authenticate(self.b)
        self.assertEqual(c.post(f'/api/v1/notifications/{self.item.pk}/state/',{'state':'read'}).status_code,404)
