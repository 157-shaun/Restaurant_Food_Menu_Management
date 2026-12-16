
from rest_framework import serializers
from orders.models import Cart, CartItem, Order, OrderItem


class CartItemSerializer(serializers.ModelSerializer):

    food_name = serializers.CharField(
        source='food.name',
        read_only=True
    )

    image = serializers.ImageField(
        source='food.image',
        read_only=True
    )

    price = serializers.DecimalField(
        source='food.price',
        max_digits=8,
        decimal_places=2,
        read_only=True
    )

    total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'id',
            'food',
            'food_name',
            'image',
            'price',
            'quantity',
            'total'
        ]

    def get_total(self, obj):
        return obj.food.price * obj.quantity


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    grand_total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'grand_total']

    def get_grand_total(self, obj):
        return sum(
            item.food.price * item.quantity
            for item in obj.items.select_related('food').all()
        )


class CheckoutSerializer(serializers.Serializer):

    full_name = serializers.CharField(max_length=100)

    phone = serializers.RegexField(
        regex=r'^[0-9]{10}$',
        max_length=10,
        error_messages={
            'invalid': 'Phone number must contain exactly 10 digits.'
        }
    )

    address = serializers.CharField()
    city = serializers.CharField(max_length=100)
    pincode = serializers.CharField(max_length=10)

    payment_method = serializers.CharField(
        max_length=30,
        required=False,
        default='Online Payment'
    )


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'food',
            'food_name',
            'quantity',
            'price'
        ]


class OrderSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    items = OrderItemSerializer(
        source='orderitem_set',
        many=True,
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            'id',
            'username',
            'invoice_number',
            'full_name',
            'phone',
            'address',
            'city',
            'pincode',
            'grand_total',
            'payment_method',
            'status',
            'order_date',
            'items'
        ]
