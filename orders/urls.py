
from django.urls import path
from . import views

urlpatterns = [
    path('create-order/', views.create_order, name='create_order'),

    path('status/<str:order_number>/', views.check_order_status, name='check_order_status'),

    path('cancel-order/<str:order_number>/', views.cancel_order, name='cancel_order'),

    path('esewa-pay/<str:order_number>/', views.initiate_esewa_payment, name='initiate_esewa_payment'),

    path('esewa-success/', views.esewa_success, name='esewa_success'),

    path('esewa-failure/', views.esewa_failure, name='esewa_failure'),
]
