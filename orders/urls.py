from django.urls import path

from . import views

app_name = 'orders'

urlpatterns = [
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('history/', views.order_history, name='order_history'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    path('producer/', views.producer_orders, name='producer_orders'),
    path('producer/status/<int:suborder_id>/', views.update_order_status, name='update_order_status'),
    path('bulk/', views.bulk_order, name='bulk_order'),
    path('recurring/', views.recurring_orders, name='recurring_orders'),
    path('recurring/create/', views.create_recurring, name='create_recurring'),
    path('recurring/create/', views.create_recurring, name='create_recurring_order'),
    path('recurring/<int:recurring_id>/cancel/', views.cancel_recurring_order, name='cancel_recurring_order'),
]
