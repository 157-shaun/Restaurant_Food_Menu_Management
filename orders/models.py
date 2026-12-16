
from django.db import models
from django.contrib.auth.models import User
from foodmenu.models import Food


# Create your models here.

class Order(models.Model):

    ORDER_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    invoice_number = models.CharField(max_length=30, unique=True)

    grand_total = models.DecimalField(max_digits=10, decimal_places=2)

    payment_method = models.CharField(
        max_length=30,
        default='Online Payment'
    )

    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS,
        default='pending'
    )

    order_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_number


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
    )

    food = models.ForeignKey(Food, on_delete=models.SET_NULL, null=True)

    food_name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()

    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.food_name


class Cart(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='cart'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Cart"


class CartItem(models.Model):

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.food.name} - {self.quantity}"
