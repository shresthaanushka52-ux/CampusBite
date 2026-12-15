
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction, IntegrityError

from .models import Order, OrderItem, Food

import json
from decimal import Decimal


# ======================================
# CREATE STUDENT ORDER
# ======================================

@csrf_exempt
def create_order(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Invalid request method."
        }, status=405)

    try:

        data = json.loads(request.body)

        student_name = data.get("student_name")
        table_number = data.get("table_number", "")
        order_number = data.get("order_number")
        cart_items = data.get("cart", [])
        payment_method = data.get("payment_method", "Cash")

        # CHECK STUDENT INFORMATION

        if not isinstance(student_name, str) or not student_name.strip():
            return JsonResponse({
                "success": False,
                "message": "Please enter your name."
            }, status=400)

        student_name = student_name.strip()

        if len(student_name) > 100:
            return JsonResponse({
                "success": False,
                "message": "Student name is too long."
            }, status=400)

        if not isinstance(table_number, str):
            return JsonResponse({
                "success": False,
                "message": "Invalid table number."
            }, status=400)

        table_number = table_number.strip()

        if len(table_number) > 20:
            return JsonResponse({
                "success": False,
                "message": "Table number is too long."
            }, status=400)

        # CHECK ORDER NUMBER

        if not isinstance(order_number, str) or not order_number.strip():
            return JsonResponse({
                "success": False,
                "message": "Invalid order number."
            }, status=400)

        order_number = order_number.strip()

        # CHECK PAYMENT METHOD

        if payment_method not in ["Cash", "eSewa", "Khalti"]:
            return JsonResponse({
                "success": False,
                "message": "Invalid payment method."
            }, status=400)

        # CHECK CART

        if not isinstance(cart_items, list) or not cart_items:
            return JsonResponse({
                "success": False,
                "message": "Your cart is empty."
            }, status=400)

        # VERIFY FOOD AND CALCULATE REAL TOTAL

        verified_items = []
        total_price = Decimal("0.00")

        for item in cart_items:

            if not isinstance(item, dict):
                return JsonResponse({
                    "success": False,
                    "message": "Invalid cart item."
                }, status=400)

            food_name = item.get("name")
            quantity = item.get("quantity")

            if not isinstance(food_name, str) or not food_name.strip():
                return JsonResponse({
                    "success": False,
                    "message": "Invalid food item."
                }, status=400)

            if (
                not isinstance(quantity, int)
                or isinstance(quantity, bool)
                or quantity < 1
            ):
                return JsonResponse({
                    "success": False,
                    "message": "Invalid food quantity."
                }, status=400)

            try:
                food = Food.objects.get(name=food_name.strip())
            except Food.DoesNotExist:
                return JsonResponse({
                    "success": False,
                    "message": "A selected food item does not exist."
                }, status=400)

            if not food.available:
                return JsonResponse({
                    "success": False,
                    "message": food.name + " is currently unavailable."
                }, status=400)

            # USE PRICE FROM DATABASE, NOT BROWSER

            item_price = food.price

            total_price += item_price * quantity

            verified_items.append({
                "food": food,
                "quantity": quantity,
                "price": item_price
            })

        # SAVE ORDER AND ITEMS TO DATABASE

        with transaction.atomic():

            order = Order.objects.create(
                student_name=student_name,
                table_number=table_number,
                total_price=total_price,
                order_number=order_number,
                payment_method=payment_method
            )

            for item in verified_items:

                OrderItem.objects.create(
                    order=order,
                    food=item["food"],
                    quantity=item["quantity"],
                    price=item["price"]
                )

        return JsonResponse({
            "success": True,
            "order_number": order.order_number,
            "payment_method": order.payment_method,
            "payment_status": order.payment_status,
            "order_status": order.order_status,
            "total_price": str(order.total_price)
        })

    except IntegrityError:

        return JsonResponse({
            "success": False,
            "message": "Order could not be saved. Please try again."
        }, status=400)

    except (json.JSONDecodeError, TypeError, ValueError):

        return JsonResponse({
            "success": False,
            "message": "Invalid order information."
        }, status=400)


# ======================================
# STAFF DASHBOARD
# ======================================

def staff_dashboard(request):

    if request.method == "POST":

        order_id = request.POST.get("order_id")

        order = get_object_or_404(Order, id=order_id)

        payment_status = request.POST.get("payment_status")
        order_status = request.POST.get("order_status")

        if payment_status in ["Pending", "Paid", "Failed"]:
            order.payment_status = payment_status

        if order_status in [
            "Received",
            "Preparing",
            "Ready",
            "Completed",
            "Cancelled"
        ]:
            order.order_status = order_status

        order.save()

        return redirect("staff_dashboard")

    orders = Order.objects.prefetch_related(
        "items__food"
    ).order_by("-created_at")

    return render(request, "staff_dashboard.html", {
        "orders": orders,
        "order_statuses": [
    "Received",
    "Preparing",
    "Ready",
    "Completed",
    "Cancelled"
    ]
    })


# ======================================
# CHECK ORDER STATUS
# ======================================

def check_order_status(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number
    )

    return JsonResponse({
        "success": True,
        "payment_method": order.payment_method,
        "payment_status": order.payment_status,
        "order_status": order.order_status
    })

# ======================================
# CANCEL STUDENT ORDER
# ======================================

@csrf_exempt
def cancel_order(request, order_number):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Invalid request method."
        }, status=405)

    try:

        data = json.loads(request.body)

        student_name = data.get("student_name", "").strip()

        if not student_name:
            return JsonResponse({
                "success": False,
                "message": "Student name is required."
            }, status=400)

        order = get_object_or_404(
            Order,
            order_number=order_number
        )

        # VERIFY STUDENT NAME

        if order.student_name.lower() != student_name.lower():
            return JsonResponse({
                "success": False,
                "message": "Order details do not match."
            }, status=403)

        # ONLY RECEIVED ORDERS CAN BE CANCELLED

        if order.order_status != "Received":
            return JsonResponse({
                "success": False,
                "message": "This order can no longer be cancelled."
            }, status=400)

        # PAID ORDERS NEED A REFUND PROCESS

        if order.payment_status == "Paid":
            return JsonResponse({
                "success": False,
                "message": "Paid orders require staff assistance to cancel."
            }, status=400)

        order.order_status = "Cancelled"
        order.save()

        return JsonResponse({
            "success": True,
            "message": "Your order has been cancelled.",
            "order_status": order.order_status
        })

    except (json.JSONDecodeError, AttributeError):

        return JsonResponse({
            "success": False,
            "message": "Invalid cancellation information."
        }, status=400)

# ======================================
# ESEWA SANDBOX PAYMENT
# ======================================

import hmac
import hashlib
import base64
import uuid
import requests
from decimal import Decimal, InvalidOperation
from django.conf import settings
from django.shortcuts import redirect



def initiate_esewa_payment(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number
    )

    if order.payment_method != "eSewa":
        return JsonResponse({
            "success": False,
            "message": "This order does not use eSewa."
        })

    if order.payment_status == "Paid":
        return JsonResponse({
            "success": False,
            "message": "This order is already paid."
        })

    transaction_uuid = str(uuid.uuid4())
    total_amount = str(order.total_price)

    # Save transaction ID in the database
    order.payment_transaction_id = transaction_uuid
    order.save()

    message = (
        f"total_amount={total_amount},"
        f"transaction_uuid={transaction_uuid},"
        f"product_code={settings.ESEWA_PRODUCT_CODE}"
    )

    signature = hmac.new(
        settings.ESEWA_SECRET_KEY.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256
    ).digest()

    signed_signature = base64.b64encode(
        signature
    ).decode("utf-8")

    return render(request, "esewa_payment.html", {
        "payment_url": settings.ESEWA_PAYMENT_URL,
        "amount": total_amount,
        "tax_amount": "0",
        "total_amount": total_amount,
        "transaction_uuid": transaction_uuid,
        "product_code": settings.ESEWA_PRODUCT_CODE,
        "product_service_charge": "0",
        "product_delivery_charge": "0",
        "success_url": request.build_absolute_uri(
            "/orders/esewa-success/"
        ),
        "failure_url": request.build_absolute_uri(
            "/orders/esewa-failure/"
        ),
        "signed_field_names": "total_amount,transaction_uuid,product_code",
        "signature": signed_signature,
    })

# ======================================
# VERIFY ESEWA PAYMENT
# ======================================

def esewa_success(request):

    encoded_data = request.GET.get("data")

    if not encoded_data:
        return JsonResponse({
            "success": False,
            "message": "No payment information received."
        }, status=400)

    try:
        decoded_data = base64.b64decode(
            encoded_data
        ).decode("utf-8")

        payment_data = json.loads(decoded_data)

        signed_fields = payment_data.get(
            "signed_field_names", ""
        ).split(",")

        if not signed_fields or any(
            field not in payment_data
            for field in signed_fields
        ):
            return JsonResponse({
                "success": False,
                "message": "Invalid payment response."
            }, status=400)

        message = ",".join(
            f"{field}={payment_data[field]}"
            for field in signed_fields
        )

        expected_signature = base64.b64encode(
            hmac.new(
                settings.ESEWA_SECRET_KEY.encode("utf-8"),
                message.encode("utf-8"),
                hashlib.sha256
            ).digest()
        ).decode("utf-8")

        if not hmac.compare_digest(
            expected_signature,
            payment_data.get("signature", "")
        ):
            return JsonResponse({
                "success": False,
                "message": "Payment signature is invalid."
            }, status=400)

        transaction_uuid = payment_data.get(
            "transaction_uuid"
        )

        order = get_object_or_404(
            Order,
            payment_transaction_id=transaction_uuid
        )

        response_amount = Decimal(
            str(payment_data.get("total_amount", "")).replace(",", "")
        )

        if (
            payment_data.get("product_code")
            != settings.ESEWA_PRODUCT_CODE
            or response_amount != order.total_price
        ):
            return JsonResponse({
                "success": False,
                "message": "Payment details do not match the order."
            }, status=400)

        # VERIFY DIRECTLY WITH ESEWA

        verification = requests.get(
            settings.ESEWA_STATUS_URL,
            params={
                "product_code": settings.ESEWA_PRODUCT_CODE,
                "total_amount": str(order.total_price),
                "transaction_uuid": transaction_uuid
            },
            timeout=15
        )

        verification.raise_for_status()
        result = verification.json()

        verified_amount = Decimal(
            str(result.get("total_amount", "")).replace(",", "")
        )

        if (
            result.get("status") == "COMPLETE"
            and result.get("transaction_uuid") == transaction_uuid
            and result.get("product_code") == settings.ESEWA_PRODUCT_CODE
            and verified_amount == order.total_price
        ):

            order.payment_status = "Paid"
            order.save()

            return JsonResponse({
                "success": True,
                "message": "Payment verified successfully!",
                "order_number": order.order_number,
                "payment_status": order.payment_status
            })

        return JsonResponse({
            "success": False,
            "message": "eSewa has not confirmed this payment yet."
        })

    except requests.RequestException:
        return JsonResponse({
            "success": False,
            "message": "Could not contact eSewa. Please check again."
        }, status=502)

    except (ValueError, TypeError, InvalidOperation, KeyError):
        return JsonResponse({
            "success": False,
            "message": "Could not verify payment information."
        }, status=400)

# ======================================
# ESEWA PAYMENT FAILURE
# ======================================

def esewa_failure(request):

    return JsonResponse({
        "success": False,
        "message": "Payment was cancelled or unsuccessful. Your order is still pending."
    })
