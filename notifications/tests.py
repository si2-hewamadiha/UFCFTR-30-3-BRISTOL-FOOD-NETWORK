from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Notification
from .utils import create_notification


class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='customer', password='testpass123')
        self.client.login(username='customer', password='testpass123')

    def test_create_notification_helper_saves_notification(self):
        notification = create_notification(
            self.user,
            'Order placed successfully',
            'Your order has been placed.',
        )

        self.assertIsNotNone(notification)
        self.assertEqual(Notification.objects.filter(user=self.user).count(), 1)
        self.assertFalse(notification.is_read)

    def test_notification_list_shows_user_notifications(self):
        create_notification(self.user, 'Product created', 'Your product was added.')

        response = self.client.get(reverse('notifications:list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Product created')

    def test_mark_notification_as_read(self):
        notification = create_notification(self.user, 'Status changed', 'Order updated.')

        response = self.client.get(reverse('notifications:mark_as_read', args=[notification.id]))
        notification.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(notification.is_read)

    def test_mark_all_notifications_as_read(self):
        create_notification(self.user, 'First notice')
        create_notification(self.user, 'Second notice')

        response = self.client.get(reverse('notifications:mark_all_read'))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Notification.objects.filter(user=self.user, is_read=False).exists())
