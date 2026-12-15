
from django.db import models


class Food(models.Model):

    name = models.CharField(max_length=100)

    description = models.TextField()

    price = models.DecimalField(max_digits=10, decimal_places=2)

    available = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Order(models.Model):

    PAYMENT_METHODS = [
        ("Cash", "Cash on Pickup"),
        ("eSewa", "eSewa"),
        ("Khalti", "Khalti"),
    ]

    PAYMENT_STATUSES = [
        ("Pending", "Pending"),
        ("Paid", "Paid"),
        ("Failed", "Failed"),
    ]

    ORDER_STATUSES = [
        ("Received", "Received"),
        ("Preparing", "Preparing"),
        ("Ready", "Ready"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    ]

    student_name = models.CharField(max_length=100)

    table_number = models.CharField(max_length=20, blank=True)

    order_number = models.CharField(max_length=20, unique=True)

    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default="Cash"
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUSES,
        default="Pending"
    )

    payment_transaction_id = models.CharField(
        max_length=100,
        blank=True
    )

    order_status = models.CharField(
        max_length=20,
        choices=ORDER_STATUSES,
        default="Received"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.order_number


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.food.name} x {self.quantity}"
