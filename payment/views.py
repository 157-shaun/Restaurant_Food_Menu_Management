from django.shortcuts import render,redirect,get_object_or_404
from orders.models import Order, OrderItem
from django.contrib.auth.decorators import login_required
from foodmenu.models import Food
import uuid
from django.db import transaction
from django.http import HttpResponse
from reportlab.pdfgen import canvas

# Create your views here.
@login_required(login_url='login')
def payment(request):

    checkout_details = request.session.get('checkout_details')

    if not checkout_details:
        return redirect('checkout')

    if request.method == 'POST':
        return redirect('confirm_order')

    return render(request, 'payment.html')



@login_required(login_url='login')
def confirm_order(request):

    checkout_details = request.session.get('checkout_details')

    if not checkout_details:
        return redirect('checkout')

    cart_data = request.session.get('cart', {})
    buy_now_data = request.session.get('buy_now')

    checkout_items = []

    # Get Buy Now item
    if buy_now_data:
        food = get_object_or_404(Food, id=buy_now_data['food_id'])
        quantity = buy_now_data['quantity']

        checkout_items.append({
            'food': food,
            'quantity': quantity
        })

    # Get Cart items
    else:
        foods = Food.objects.filter(id__in=cart_data.keys())

        for food in foods:
            quantity = cart_data[str(food.id)]

            checkout_items.append({
                'food': food,
                'quantity': quantity
            })

    if not checkout_items:
        return redirect('food_list')

    grand_total = sum(
        item['food'].price * item['quantity']
        for item in checkout_items
    )

    # Create order and order items
    with transaction.atomic():

        order = Order.objects.create(
            user=request.user,
            full_name=checkout_details['full_name'],
            phone=checkout_details['phone'],
            address=checkout_details['address'],
            city=checkout_details['city'],
            pincode=checkout_details['pincode'],
            invoice_number='FM-' + uuid.uuid4().hex[:10].upper(),
            grand_total=grand_total,
            payment_method=checkout_details['payment_method']
        )

        for item in checkout_items:
            OrderItem.objects.create(
                order=order,
                food=item['food'],
                food_name=item['food'].name,
                quantity=item['quantity'],
                price=item['food'].price
            )

    # Clear session after successful order creation
    request.session.pop('cart', None)
    request.session.pop('buy_now', None)
    request.session.pop('checkout_details', None)

    return redirect('order_success', order_id=order.id)


@login_required(login_url='login')
def invoice(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        f'attachment; filename="FoodMenu_Invoice_{order.invoice_number}.pdf"'
    )

    pdf = canvas.Canvas(response)

    # FoodMenu heading
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(50, 800, "FoodMenu")

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 765, "INVOICE")

    # Invoice details
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 735, f"Invoice Number: {order.invoice_number}")
    pdf.drawString(
        50, 715,
        f"Order Date: {order.order_date.strftime('%d-%m-%Y')}"
    )

    # Customer details
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 675, "Customer Details")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 650, f"Name: {order.full_name}")
    pdf.drawString(50, 630, f"Phone: {order.phone}")
    pdf.drawString(50, 610, f"Address: {order.address}")
    pdf.drawString(50, 590, f"City: {order.city}")
    pdf.drawString(50, 570, f"PIN Code: {order.pincode}")

    # Ordered items
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 530, "Ordered Items")

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, 500, "Food Item")
    pdf.drawString(450, 500, "Quantity")

    y = 475

    pdf.setFont("Helvetica", 11)

    for item in order.orderitem_set.all():

        if y < 80:
            pdf.showPage()
            y = 800
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(50, y, "Food Item")
            pdf.drawString(450, y, "Quantity")
            y -= 25
            pdf.setFont("Helvetica", 11)

        pdf.drawString(50, y, item.food_name)
        pdf.drawString(450, y, str(item.quantity))

        y -= 25

    # Grand total
    y -= 20

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(
        50, y,
        f"Grand Total: Rs. {order.grand_total:.2f}"
    )

    y -= 30

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50, y,
        f"Payment Method: {order.payment_method}"
    )

    pdf.save()

    return response

@login_required(login_url='login')
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'order_success.html', {
        'order': order
    })
