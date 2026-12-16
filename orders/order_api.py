
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework import status

from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils.crypto import get_random_string

from orders.models import Order, OrderItem
from orders.models import Cart, CartItem

from orders.serializers import (
    CartSerializer,
    CheckoutSerializer,
    OrderSerializer
)

from foodmenu.models import Food


# PDF Invoice Imports
from io import BytesIO
from django.http import HttpResponse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from xml.sax.saxutils import escape


# Admin Permission
class IsSuperUser(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


# Add Food to Cart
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


# View Cart
class ViewCartView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # Get the logged-in user's cart
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        # Serialize cart data
        serializer = CartSerializer(cart)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# Update Cart Item
class UpdateCartItemView(APIView):

    permission_classes = [IsAuthenticated]

    def put(self, request, item_id):

        # Get logged-in user's cart
        cart = get_object_or_404(
            Cart,
            user=request.user
        )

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

        return Response(
            {
                'message': 'Cart quantity updated successfully!',
                'cart': serializer.data
            },
            status=status.HTTP_200_OK
        )


# Remove Cart Item
class RemoveCartItemView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):

        # Get logged-in user's cart
        cart = get_object_or_404(
            Cart,
            user=request.user
        )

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

        return Response(
            {
                'message': 'Item removed from cart successfully!',
                'cart': serializer.data
            },
            status=status.HTTP_200_OK
        )


# Checkout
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
        cart = get_object_or_404(
            Cart,
            user=request.user
        )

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

            # Create pending order request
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
                    'payment_method',
                    'Online Payment'
                ),
                status='pending'
            )

            # Create order items
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    food=item.food,
                    food_name=item.food.name,
                    quantity=item.quantity,
                    price=item.food.price
                )

            # Clear cart after order request creation
            cart_items.delete()

        return Response(
            {
                'message': 'Order request sent to admin successfully!',
                'invoice_number': order.invoice_number,
                'grand_total': order.grand_total,
                'status': order.status
            },
            status=status.HTTP_201_CREATED
        )


# Buy Now - Create Order Request
class BuyNowView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        # Validate customer details
        serializer = CheckoutSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get food ID and quantity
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

        # Get available food
        food = get_object_or_404(
            Food,
            id=food_id,
            is_available=True
        )

        # Calculate total using database price
        grand_total = food.price * quantity

        with transaction.atomic():

            invoice_number = 'INV-' + get_random_string(10).upper()

            # Create pending order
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
                    'payment_method',
                    'Online Payment'
                ),
                status='pending'
            )

            # Create order item
            OrderItem.objects.create(
                order=order,
                food=food,
                food_name=food.name,
                quantity=quantity,
                price=food.price
            )

        return Response(
            {
                'message': 'Buy Now order request sent successfully!',
                'invoice_number': order.invoice_number,
                'grand_total': order.grand_total,
                'status': order.status
            },
            status=status.HTTP_201_CREATED
        )


# User Order History
class OrderHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # Get only approved orders belonging to logged-in user
        orders = Order.objects.filter(
            user=request.user,
            status='approved'
        ).order_by('-order_date')

        serializer = OrderSerializer(
            orders,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# Admin - View Pending Order Requests
class AdminOrderRequestsView(APIView):

    permission_classes = [IsSuperUser]

    def get(self, request):

        # Get all pending order requests
        orders = Order.objects.filter(
            status='pending'
        ).select_related(
            'user'
        ).prefetch_related(
            'orderitem_set'
        ).order_by('-order_date')

        serializer = OrderSerializer(
            orders,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# Admin - Approve or Reject Order
class AdminOrderRequestActionView(APIView):

    permission_classes = [IsSuperUser]

    def post(self, request, order_id):

        action = request.data.get('action')

        # Validate action
        if action not in ['approve', 'reject']:
            return Response(
                {'error': 'Invalid action.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get only pending order
        order = get_object_or_404(
            Order,
            id=order_id,
            status='pending'
        )

        # Approve or reject order
        if action == 'approve':

            order.status = 'approved'
            message = 'Order approved successfully!'

        else:

            order.status = 'rejected'
            message = 'Order rejected successfully!'

        order.save()

        return Response(
            {
                'message': message,
                'status': order.status,
                'invoice_number': order.invoice_number
            },
            status=status.HTTP_200_OK
        )


# Delete Order
class DeleteOrderView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, order_id):

        order = get_object_or_404(
            Order,
            id=order_id,
            user=request.user
        )

        order.delete()

        return Response(
            {
                "message": "Order deleted successfully!"
            },
            status=status.HTTP_200_OK
        )


# Download Invoice PDF
class DownloadInvoiceView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):

        # Get only the order belonging to the logged-in user
        order = get_object_or_404(
            Order,
            id=order_id,
            user=request.user
        )

        # Create PDF in memory
        buffer = BytesIO()

        pdf = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'InvoiceTitle',
            parent=styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#ff7043'),
            spaceAfter=15
        )

        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=13,
            spaceBefore=12,
            spaceAfter=8
        )

        normal_style = styles['Normal']

        elements = []

        # Invoice heading
        elements.append(
            Paragraph("FoodMenu", title_style)
        )

        elements.append(
            Paragraph("INVOICE", styles['Heading2'])
        )

        elements.append(Spacer(1, 10))

        # Invoice information
        invoice_details = [
            ["Invoice Number:", order.invoice_number],
            [
                "Order Date:",
                order.order_date.strftime("%d-%m-%Y %I:%M %p")
            ],
            [
                "Payment Method:",
                escape(order.payment_method)
            ],
        ]

        invoice_table = Table(
            invoice_details,
            colWidths=[120, 350]
        )

        invoice_table.setStyle(
            TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ])
        )

        elements.append(invoice_table)
        elements.append(Spacer(1, 15))

        # Customer details
        elements.append(
            Paragraph("Customer Details", heading_style)
        )

        customer_details = [
            ["Name:", escape(order.full_name)],
            ["Phone:", escape(order.phone)],
            [
                "Address:",
                Paragraph(
                    escape(
                        f"{order.address}, {order.city}, PIN: {order.pincode}"
                    ),
                    normal_style
                )
            ],
        ]

        customer_table = Table(
            customer_details,
            colWidths=[120, 350]
        )

        customer_table.setStyle(
            TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ])
        )

        elements.append(customer_table)
        elements.append(Spacer(1, 15))

        # Ordered food items
        elements.append(
            Paragraph("Order Details", heading_style)
        )

        data = [
            ["Food Item", "Quantity", "Price", "Total"]
        ]

        order_items = order.orderitem_set.all()

        for item in order_items:

            item_total = item.price * item.quantity

            data.append([
                Paragraph(
                    escape(item.food_name),
                    normal_style
                ),
                str(item.quantity),
                f"Rs. {item.price:.2f}",
                f"Rs. {item_total:.2f}",
            ])

        items_table = Table(
            data,
            colWidths=[220, 65, 85, 100],
            repeatRows=1
        )

        items_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff7043')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
            ])
        )

        elements.append(items_table)
        elements.append(Spacer(1, 20))

        # Footer
        elements.append(
            Paragraph(
                "Thank you for ordering with FoodMenu",
                ParagraphStyle(
                    'Footer',
                    parent=normal_style,
                    alignment=1,
                    textColor=colors.grey
                )
            )
        )

        # Generate PDF
        pdf.build(elements)

        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/pdf'
        )

        response['Content-Disposition'] = (
            f'attachment; filename="invoice-{order.invoice_number}.pdf"'
        )

        buffer.close()

        return response
