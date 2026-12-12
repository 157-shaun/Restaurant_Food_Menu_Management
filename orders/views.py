from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.decorators import login_required
from foodmenu.models import Food
import uuid
from django.db import transaction
from orders.models import Order, OrderItem

# Create your views here.
@login_required(login_url='login')
def add_to_cart(request, food_id):

    food = get_object_or_404(Food, id=food_id)

    if request.method == 'POST':

        quantity = int(request.POST.get('quantity', 1))

        if quantity < 1:
            quantity = 1

        cart = request.session.get('cart', {})

        food_id = str(food.id)

        if food_id in cart:
            cart[food_id] += quantity
        else:
            cart[food_id] = quantity

        request.session['cart'] = cart

        return redirect('cart')

    return redirect('food_detail', food_id=food.id)


@login_required(login_url='login')
def buy_now(request, food_id):

    food = get_object_or_404(Food, id=food_id)

    if request.method == 'POST':

        quantity = int(request.POST.get('quantity', 1))

        if quantity < 1:
            quantity = 1

        request.session['buy_now'] = {
            'food_id': food.id,
            'quantity': quantity
        }

        return redirect('checkout')

    return redirect('food_detail', food_id=food.id)
        
@login_required(login_url='login')
@login_required(login_url='login')
def cart(request):

    cart_data = request.session.get('cart', {})

    if request.method == 'POST':

        food_id = request.POST.get('food_id')
        action = request.POST.get('action')

        if food_id in cart_data:

            if action == 'increase':
                cart_data[food_id] += 1

            elif action == 'decrease':
                cart_data[food_id] -= 1

                if cart_data[food_id] < 1:
                    cart_data[food_id] = 1

            elif action == 'remove':
                del cart_data[food_id]

        request.session['cart'] = cart_data

        return redirect('cart')

    cart_items = []
    grand_total = 0

    for food_id, quantity in cart_data.items():

        food = get_object_or_404(Food, id=food_id)

        total = food.price * quantity
        grand_total += total

        cart_items.append({
            'food': food,
            'quantity': quantity,
            'total': total
        })

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'grand_total': grand_total
    })


@login_required(login_url='login')
def checkout(request):

    cart_data = request.session.get('cart', {})
    buy_now_data = request.session.get('buy_now')

    checkout_items = []
    grand_total = 0

    # Get Buy Now item or cart items
    if buy_now_data:
        food = get_object_or_404(Food, id=buy_now_data['food_id'])
        quantity = buy_now_data['quantity']

        checkout_items.append({
            'food': food,
            'quantity': quantity,
            'total': food.price * quantity
        })

    else:
        foods = Food.objects.filter(id__in=cart_data.keys())

        for food in foods:
            quantity = cart_data[str(food.id)]

            checkout_items.append({
                'food': food,
                'quantity': quantity,
                'total': food.price * quantity
            })

    for item in checkout_items:
        grand_total += item['total']

    if not checkout_items:
        return redirect('food_list')

    # Handle checkout form submission
    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        pincode = request.POST.get('pincode', '').strip()
        payment_method = request.POST.get('payment_method')

        if not all([full_name, phone, address, city, pincode]):
            return render(request, 'checkout.html', {
                'checkout_items': checkout_items,
                'grand_total': grand_total,
                'error': 'Please fill in all delivery details.'
            })

        if payment_method not in ['cod', 'online']:
            return render(request, 'checkout.html', {
                'checkout_items': checkout_items,
                'grand_total': grand_total,
                'error': 'Please select a valid payment method.'
            })

        # Save delivery details temporarily in the session
        request.session['checkout_details'] = {
            'full_name': full_name,
            'phone': phone,
            'address': address,
            'city': city,
            'pincode': pincode,
            'payment_method': (
                'Online Payment' if payment_method == 'online'
                else 'Cash on Delivery'
            )
        }

        return redirect('payment')

    return render(request, 'checkout.html', {
        'checkout_items': checkout_items,
        'grand_total': grand_total
    })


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

    return redirect('invoice', order_id=order.id)
