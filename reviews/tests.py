from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Producer, Product

from .models import Review


class ReviewTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username='customer', password='testpass123')
        self.producer_user = User.objects.create_user(username='producer', password='testpass123')
        self.producer = Producer.objects.create(user=self.producer_user, farm_name='Review Farm')
        self.category = Category.objects.create(name='Bakery', slug='bakery')
        self.product = Product.objects.create(
            producer=self.producer,
            category=self.category,
            name='Bread',
            slug='bread',
            description='Fresh bread',
            price=Decimal('2.00'),
            unit='loaf',
            stock_quantity=5,
        )

    def test_review_list_view_returns_response(self):
        response = self.client.get(reverse('reviews:review_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Reviews')

    def test_review_creation(self):
        review = Review.objects.create(
            user=self.customer,
            product=self.product,
            rating=4,
            comment='Good quality.',
        )

        self.assertEqual(str(review), 'Bread - 4')
        self.assertEqual(self.product.reviews.count(), 1)

    def test_user_can_review_product_only_once(self):
        Review.objects.create(user=self.customer, product=self.product, rating=5)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(user=self.customer, product=self.product, rating=3)
