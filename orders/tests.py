from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from notifications.models import Notification
from products.models import Category, Producer, Product

from .models import Cart, CartItem, Order, SubOrder


class OrderWorkflowTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username='customer', password='testpass123')
        self.producer_user = User.objects.create_user(username='producer', password='testpass123')
        self.producer = Producer.objects.create(
            user=self.producer_user,
            farm_name='Local Farm',
        )
        self.category = Category.objects.create(
            name='Fruit',
            slug='fruit',
            description='Fresh fruit',
        )
        self.product = Product.objects.create(
            producer=self.producer,
            category=self.category,
            name='Apples',
            slug='apples',
            description='Fresh apples',
            price=Decimal('3.00'),
            unit='kg',
            stock_quantity=10,
        )

    def test_add_to_cart_creates_cart_item(self):
        self.client.login(username='customer', password='testpass123')

        response = self.client.get(reverse('orders:add_to_cart', args=[self.product.id]))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(CartItem.objects.filter(cart__user=self.customer, product=self.product).count(), 1)

    def test_checkout_creates_order_suborder_and_notifications(self):
        self.client.login(username='customer', password='testpass123')
        cart = Cart.objects.create(user=self.customer)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)

        response = self.client.post(reverse('orders:checkout'), {
            'delivery_date': timezone.localdate() + timedelta(days=3),
            'delivery_address': '1 Test Street',
            'instructions': 'Leave at reception',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.filter(customer=self.customer).count(), 1)
        self.assertEqual(SubOrder.objects.filter(producer=self.producer).count(), 1)
        self.assertEqual(Notification.objects.filter(user=self.customer).count(), 1)
        self.assertEqual(Notification.objects.filter(user=self.producer_user).count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 8)

    def test_producer_can_update_suborder_status(self):
        order = Order.objects.create(
            customer=self.customer,
            delivery_address='1 Test Street',
            delivery_date=timezone.localdate() + timedelta(days=3),
            subtotal=Decimal('3.00'),
            total=Decimal('3.00'),
        )
        suborder = SubOrder.objects.create(
            order=order,
            producer=self.producer,
            subtotal=Decimal('3.00'),
            producer_payment=Decimal('2.85'),
            delivery_date=order.delivery_date,
        )
        self.client.login(username='producer', password='testpass123')

        response = self.client.post(
            reverse('orders:update_order_status', args=[suborder.id]),
            {'status': 'confirmed'},
        )
        suborder.refresh_from_db()
        order.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(suborder.status, 'confirmed')
        self.assertEqual(order.status, 'processing')
        self.assertEqual(Notification.objects.filter(user=self.customer).count(), 1)
