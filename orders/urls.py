from django.urls import path,include
from orders import views
from orders.order_api import(AddToCartView,ViewCartView,UpdateCartItemView,
RemoveCartItemView,CheckoutView,OrderHistoryView,DownloadInvoiceView,DeleteOrderView)

urlpatterns = [
    path('add-to-cart/<int:food_id>/', views.add_to_cart, name='add_to_cart'),
    path('buy-now/<int:food_id>/', views.buy_now, name='buy_now'),    
    path("cart-page/", views.cart, name="cart_page"),
    path("checkout-page/", views.checkout, name="checkout_page"),
    
    
    path('cart/add/', AddToCartView.as_view(), name='add_to_cart'),
    path('cart/', ViewCartView.as_view(), name='view_cart'),
    path('cart/update/<int:item_id>/', UpdateCartItemView.as_view(), name='update_cart_item'),
    path('cart/remove/<int:item_id>/',RemoveCartItemView.as_view(),name='remove_cart_item'),
    path('checkout/', CheckoutView.as_view(), name='api_checkout'),
    path('history/', OrderHistoryView.as_view(), name='order_history'),
    path(
    'delete/<int:order_id>/', DeleteOrderView.as_view(),name='delete_order'),
    path('invoice/<int:order_id>/',DownloadInvoiceView.as_view(),name='download_invoice'
),
]
