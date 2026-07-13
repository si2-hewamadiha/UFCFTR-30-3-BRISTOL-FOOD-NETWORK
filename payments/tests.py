from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from notifications.models import Notification
from orders.models import Order

from .models import Payment


class PaymentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='customer', password='testpass123')
        self.order = Order.objects.create(
            customer=self.user,
            delivery_address='1 Test Street',
            delivery_date=timezone.localdate() + timedelta(days=3),
            subtotal=Decimal('10.00'),
            total=Decimal('10.00'),
        )
        self.client.login(username='customer', password='testpass123')

    def test_payment_model_string_uses_order_number(self):
        payment = Payment.objects.create(
            user=self.user,
            order=self.order,
            amount=Decimal('10.00'),
            payment_method='card',
        )

        self.assertIn(self.order.order_number, str(payment))

    def test_payment_page_loads_for_order_owner(self):
        response = self.client.get(reverse('payments:payment_page', args=[self.order.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.order_number)

    def test_payment_success_confirms_order_and_creates_notification(self):
        response = self.client.get(reverse('payments:payment_success', args=[self.order.id]))
        self.order.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.order.status, 'confirmed')
        self.assertEqual(Notification.objects.filter(user=self.user, title='Payment successful').count(), 1)

    def test_payment_cancel_cancels_order_and_creates_notification(self):
        response = self.client.get(reverse('payments:payment_cancel', args=[self.order.id]))
        self.order.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.order.status, 'cancelled')
        self.assertEqual(Notification.objects.filter(user=self.user, title='Payment cancelled').count(), 1)
