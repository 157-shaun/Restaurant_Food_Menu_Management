
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils.crypto import get_random_string

from orders.models import Order, OrderItem
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer,CheckoutSerializer,OrderSerializer
from foodmenu.models import Food


class AddToCartView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        food_id = request.data.get('food_id')
        quantity = request.data.get('quantity', 1)

        # Validate quantity
        try:
            quantity = int(quantity)

            if quantity < 1:
                return Response(
                    {'error': 'Quantity must be at least 1.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid quantity.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get food item
        food = get_object_or_404(Food, id=food_id)

        # Get or create user's cart
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        # Add food or update existing quantity
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            food=food,
            defaults={'quantity': quantity}
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        # Return updated cart
        serializer = CartSerializer(cart)

        return Response(
            {
                'message': 'Food added to cart successfully!',
                'cart': serializer.data
            },
            status=status.HTTP_200_OK
        )


class ViewCartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Get the logged-in user's cart
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        # Serialize cart data
        serializer = CartSerializer(cart)

        return Response(serializer.data, status=status.HTTP_200_OK)
    
class UpdateCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, item_id):
        # Get logged-in user's cart
        cart = get_object_or_404(Cart, user=request.user)

        # Get cart item belonging to this cart
        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        # Get new quantity
        quantity = request.data.get('quantity')

        try:
            quantity = int(quantity)

            if quantity < 1:
                return Response(
                    {'error': 'Quantity must be at least 1.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid quantity.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update quantity
        cart_item.quantity = quantity
        cart_item.save()

        # Return updated cart
        serializer = CartSerializer(cart)

        return Response({
            'message': 'Cart quantity updated successfully!',
            'cart': serializer.data
        }, status=status.HTTP_200_OK)
        
class RemoveCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        # Get logged-in user's cart
        cart = get_object_or_404(Cart, user=request.user)

        # Get cart item
        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        # Delete cart item
        cart_item.delete()

        # Return updated cart
        serializer = CartSerializer(cart)

        return Response({
            'message': 'Item removed from cart successfully!',
            'cart': serializer.data
        }, status=status.HTTP_200_OK)
        

class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):

        # Validate customer details
        serializer = CheckoutSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get user's cart
        cart = get_object_or_404(Cart, user=request.user)

        cart_items = cart.items.select_related('food').all()

        if not cart_items.exists():
            return Response(
                {'error': 'Your cart is empty.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calculate grand total
        grand_total = sum(
            item.food.price * item.quantity
            for item in cart_items
        )

        with transaction.atomic():

            invoice_number = 'INV-' + get_random_string(10).upper()

            order = Order.objects.create(
                user=request.user,
                full_name=serializer.validated_data['full_name'],
                phone=serializer.validated_data['phone'],
                address=serializer.validated_data['address'],
                city=serializer.validated_data['city'],
                pincode=serializer.validated_data['pincode'],
                invoice_number=invoice_number,
                grand_total=grand_total,
                payment_method=serializer.validated_data.get(
                    'payment_method', 'Online Payment'
                )
            )

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    food=item.food,
                    food_name=item.food.name,
                    quantity=item.quantity,
                    price=item.food.price
                )

            # Clear cart after order creation
            cart_items.delete()

        return Response({
            'message': 'Order placed successfully!',
            'invoice_number': order.invoice_number,
            'grand_total': order.grand_total
        }, status=status.HTTP_201_CREATED)
        
        
class OrderHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        orders = Order.objects.filter(
            user=request.user
        ).order_by('-order_date')

        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)