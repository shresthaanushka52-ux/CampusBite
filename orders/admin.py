
from django.contrib import admin
from .models import Food, Order, OrderItem


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "price",
        "available",
    )

    list_filter = (
        "available",
    )

    search_fields = (
        "name",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "order_number",
        "student_name",
        "table_number",
        "total_price",
        "payment_method",
        "payment_status",
        "order_status",
        "created_at",
    )

    list_filter = (
        "payment_method",
        "payment_status",
        "order_status",
        "created_at",
    )

    search_fields = (
        "order_number",
        "student_name",
        "table_number",
        "payment_transaction_id",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "order_number",
        "created_at",
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        "order",
        "food",
        "quantity",
        "price",
    )

    search_fields = (
        "order__order_number",
        "food__name",
    )
