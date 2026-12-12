from django.urls import path
from payment import views

urlpatterns = [
    path('payment/', views.payment, name='payment'),
    path('confirm-order/', views.confirm_order, name='confirm_order'),
    path('invoice/<int:order_id>/', views.invoice, name='invoice'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
]
