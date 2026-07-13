from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('producer/dashboard/', views.producer_dashboard, name='producer_dashboard'),
    path('producer/profile/', views.producer_profile, name='producer_profile'),
    path('producer/products/add/', views.producer_product_create, name='producer_product_create'),
    path('producer/products/<int:product_id>/edit/', views.producer_product_edit, name='producer_product_edit'),
    path('producer/products/<int:product_id>/delete/', views.producer_product_delete, name='producer_product_delete'),
    path('', views.product_list, name='product_list'),
    path('surplus/', views.surplus_deals, name='surplus_deals'),  # Must come before slug
    path('<slug:slug>/', views.product_detail, name='product_detail'),
]
