from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Producer, Product


class CoreViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='producer', password='testpass123')
        self.producer = Producer.objects.create(user=self.user, farm_name='Test Farm')
        self.category = Category.objects.create(
            name='Vegetables',
            slug='vegetables',
            description='Fresh vegetables',
        )
        self.product = Product.objects.create(
            producer=self.producer,
            category=self.category,
            name='Organic Carrots',
            slug='organic-carrots',
            description='Fresh local carrots',
            price=Decimal('2.50'),
            unit='kg',
            stock_quantity=10,
            organic_certified=True,
        )

    def test_home_page_loads_with_products(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Organic Carrots')

    def test_home_search_filters_products(self):
        response = self.client.get(reverse('home'), {'q': 'carrots'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Organic Carrots')

    def test_contact_page_loads(self):
        response = self.client.get(reverse('contact'))

        self.assertEqual(response.status_code, 200)
