
// ======================================
// CAMPUSBITE SHOPPING CART
// ======================================

let cart = [];
let statusCheckInterval = null;
let orderSubmitting = false;


// ======================================
// ADD FOOD TO CART
// ======================================

function addToCart(foodName, price) {

    let existingItem = cart.find(function(item) {
        return item.name === foodName;
    });

    if (existingItem) {
        existingItem.quantity++;
    } else {
        cart.push({
            name: foodName,
            price: price,
            quantity: 1
        });
    }

    displayCart();
}


// ======================================
// DISPLAY CART
// ======================================

function displayCart() {

    let cartItems = document.getElementById("cart-items");
    let total = document.getElementById("total");
    let cartCount = document.getElementById("cart-count");

    let totalItems = 0;

    cart.forEach(function(item) {
        totalItems += item.quantity;
    });

    if (cartCount) {
        cartCount.innerText = totalItems;
    }

    cartItems.innerHTML = "";

    if (cart.length === 0) {

        cartItems.innerHTML =
            '<p class="empty-cart">Your cart is empty.</p>';

        total.innerText = "0";
        return;
    }

    let totalPrice = 0;

    cart.forEach(function(item, index) {

        let itemTotal = item.price * item.quantity;
        totalPrice += itemTotal;

        let itemElement = document.createElement("div");

        itemElement.className = "cart-item";

        itemElement.innerHTML = `

            <div class="item-name">
                ${item.name}
            </div>

            <div class="quantity-controls">

                <button type="button"
                    onclick="decreaseQuantity(${index})">
                    −
                </button>

                <span class="quantity">
                    ${item.quantity}
                </span>

                <button type="button"
                    onclick="increaseQuantity(${index})">
                    +
                </button>

            </div>

            <div class="item-price">
                Rs. ${itemTotal}
            </div>

            <button type="button"
                class="remove-btn"
                onclick="removeItem(${index})">
                🗑️
            </button>

        `;

        cartItems.appendChild(itemElement);

    });

    total.innerText = totalPrice;
}


// ======================================
// INCREASE QUANTITY
// ======================================

function increaseQuantity(index) {

    cart[index].quantity++;

    displayCart();
}


// ======================================
// DECREASE QUANTITY
// ======================================

function decreaseQuantity(index) {

    if (cart[index].quantity > 1) {
        cart[index].quantity--;
    } else {
        cart.splice(index, 1);
    }

    displayCart();
}


// ======================================
// REMOVE ITEM
// ======================================

function removeItem(index) {

    cart.splice(index, 1);

    displayCart();
}


// ======================================
// PLACE ORDER
// ======================================

function placeOrder() {

    if (orderSubmitting) {
        return;
    }

    let studentName =
        document.getElementById("studentName").value.trim();

    let tableNumber =
        document.getElementById("tableNumber").value.trim();

    let selectedPayment =
        document.querySelector(
            'input[name="paymentMethod"]:checked'
        );

    // CHECK STUDENT NAME

    if (studentName === "") {
        alert("Please enter your name first.");
        return;
    }

    // CHECK CART

    if (cart.length === 0) {
        alert("Please add at least one item to your cart.");
        return;
    }

    // CHECK PAYMENT METHOD

    if (!selectedPayment) {
        alert("Please select a payment method.");
        return;
    }

    let paymentMethod = selectedPayment.value;

    // CALCULATE TOTAL

    let totalPrice = 0;

    cart.forEach(function(item) {
        totalPrice += item.price * item.quantity;
    });

    // GENERATE ORDER NUMBER

    let orderNumber =
        "CB" + Math.floor(1000 + Math.random() * 9000);

    orderSubmitting = true;

    // SEND ORDER TO DJANGO

    fetch("/orders/create-order/", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            student_name: studentName,
            table_number: tableNumber,
            total_price: totalPrice,
            order_number: orderNumber,
            payment_method: paymentMethod,
            cart: cart
        })

    })

    .then(function(response) {
        return response.json();
    })

    .then(function(data) {

        if (!data.success) {

            alert(
                data.message ||
                "Something went wrong. Please try again."
            );

            return;
        }

        // REDIRECT TO ESEWA IF SELECTED

        if (paymentMethod === "eSewa") {

            window.location.href =
                "/orders/esewa-pay/" + data.order_number + "/";

            return;
        }

        // SHOW ORDER INFORMATION

        document.getElementById("orderNumber").innerText =
            data.order_number;

        document.getElementById("confirmedName").innerText =
            studentName;

        document.getElementById("confirmedTotal").innerText =
            totalPrice;

        document.getElementById("confirmedTable").innerText =
            tableNumber;

        document.getElementById("confirmedMethod").innerText =
            data.payment_method;

        document.getElementById("confirmedPayment").innerText =
            data.payment_status;

        document.getElementById("confirmedStatus").innerText =
            "Received";

        // SHOW CONFIRMATION

        document.getElementById("confirmation").style.display =
            "block";

        // START AUTOMATIC STATUS UPDATES

        startOrderStatusUpdates(data.order_number);

        // SCROLL TO CONFIRMATION

        document.getElementById("confirmation")
            .scrollIntoView({
                behavior: "smooth"
            });

        // SUCCESS MESSAGE

        alert(
            "Order placed successfully!\n\n" +
            "Order Number: " +
            data.order_number
        );

        // EMPTY CART

        cart = [];

        displayCart();

    })

    .catch(function(error) {

        console.error(error);

        alert("Could not connect to the server.");

    })

    .finally(function() {

        orderSubmitting = false;

    });

}


// ======================================
// AUTOMATIC ORDER STATUS UPDATES
// ======================================

function startOrderStatusUpdates(orderNumber) {

    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }

    function checkStatus() {

        fetch("/orders/status/" + orderNumber + "/")

        .then(function(response) {
            return response.json();
        })

        .then(function(data) {

            if (data.success) {

                document.getElementById("confirmedPayment").innerText =
                    data.payment_status;

                document.getElementById("confirmedStatus").innerText =
                    data.order_status;

                document.getElementById("confirmedMethod").innerText =
                    data.payment_method;

            }

        })

        .catch(function(error) {
            console.error("Status update error:", error);
        });

    }

    checkStatus();

    statusCheckInterval = setInterval(checkStatus, 5000);

}


// ======================================
// FOOD SEARCH AND CATEGORY FILTERING
// ======================================

document.addEventListener("DOMContentLoaded", function() {

    const searchInput =
        document.getElementById("menuSearch");

    const categoryButtons =
        document.querySelectorAll(".category-item");

    const foodCards =
        document.querySelectorAll(".food-card");

    let selectedCategory = "all";


    function filterFood() {

        if (!searchInput) {
            return;
        }

        const searchText =
            searchInput.value.toLowerCase().trim();

        foodCards.forEach(function(card) {

            const foodName =
                card.dataset.foodName || "";

            const category =
                card.dataset.category || "";

            const matchesSearch =
                foodName.toLowerCase().includes(searchText);

            const matchesCategory =
                selectedCategory === "all" ||
                category === selectedCategory;

            if (matchesSearch && matchesCategory) {
                card.style.display = "";
            } else {
                card.style.display = "none";
            }

        });

    }


    // SEARCH FOOD

    if (searchInput) {

        searchInput.addEventListener("input", function() {
            filterFood();
        });

    }


    // CATEGORY BUTTONS

    categoryButtons.forEach(function(button) {

        button.addEventListener("click", function() {

            selectedCategory = button.dataset.category;

            categoryButtons.forEach(function(item) {
                item.classList.remove("active");
            });

            button.classList.add("active");

            filterFood();

        });

    });

});


// ======================================
// CLEAR ENTIRE CART
// ======================================

function clearCart() {

    if (cart.length === 0) {
        alert("Your cart is already empty.");
        return;
    }

    let confirmClear = confirm(
        "Are you sure you want to remove all items from your cart?"
    );

    if (confirmClear) {

        cart = [];

        displayCart();

        alert("Your cart has been cleared!");

    }

}


// ======================================
// CANCEL STUDENT ORDER
// ======================================

function cancelOrder() {

    let orderNumber =
        document.getElementById("orderNumber").innerText;

    let studentName =
        document.getElementById("confirmedName").innerText;

    if (!orderNumber || !studentName) {
        alert("No order found.");
        return;
    }

    let confirmCancel = confirm(
        "Are you sure you want to cancel this order?"
    );

    if (!confirmCancel) {
        return;
    }

    fetch("/orders/cancel-order/" + orderNumber + "/", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            student_name: studentName
        })

    })

    .then(function(response) {
        return response.json();
    })

    .then(function(data) {

        if (data.success) {

            document.getElementById("confirmedStatus").innerText =
                "Cancelled";

            document.getElementById("cancelOrderBtn").style.display =
                "none";

            if (statusCheckInterval) {

                clearInterval(statusCheckInterval);

                statusCheckInterval = null;

            }

            alert("Your order has been cancelled successfully.");

        } else {

            alert(
                data.message ||
                "Could not cancel your order."
            );

        }

    })

    .catch(function(error) {

        console.error(error);

        alert("Could not connect to the server.");

    });

}