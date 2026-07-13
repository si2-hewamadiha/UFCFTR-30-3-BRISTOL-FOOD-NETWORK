from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.AccountLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register_choice, name='register_choice'),
    path('register/customer/', views.register_customer, name='register_customer'),
    path('register/producer/', views.register_producer, name='register_producer'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    # path('address/add/', views.add_address, name='add_address'),  # Commented out until we create this view
]
