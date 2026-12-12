from django.urls import path
from orders import views

urlpatterns = [
    path('add-to-cart/<int:food_id>/', views.add_to_cart, name='add_to_cart'),
    path('buy-now/<int:food_id>/', views.buy_now, name='buy_now'),    
    path("cart/", views.cart, name="cart"),
    path("checkout/", views.checkout, name="checkout"),
]
