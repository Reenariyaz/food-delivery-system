from datetime import datetime
from data import (restaurants, menu_items, customers, carts, orders, COUPONS, ORDER_STATUS_FLOW)
from models import Customer, Cart, Order, get_payment_processor
from utils import build_bill, build_lines, calculate_subtotal, is_coupon_eligible
from exceptions import NotFoundError, BusinessRuleError, ConflictError
from exceptions import NotFoundError, BusinessRuleError, ConflictError


def get_customer(customer_id):
    customer = customers.get(customer_id)
    if customer is None:
        raise NotFoundError("Customer not found")
    return customer

def register_customer(customer_id, name, mobile, address):
    if customer_id in customers:
        raise ConflictError("Customer ID already exists")
    if any(c.mobile == mobile for c in customers.values()):
        raise ConflictError("Mobile number already registered")
    customer = Customer(customer_id, name, mobile, address)   # validates inside
    customers[customer_id] = customer
    carts[customer_id] = Cart(customer_id)    # every customer gets an empty cart
    return customer

def list_restaurants(cuisine=None, is_open=None):
    result = list(restaurants.values())
    if cuisine is not None:
        result = [r for r in result if r.cuisine.lower() == cuisine.strip().lower()]
    if is_open is not None:
        result = [r for r in result if r.is_open == is_open]
    return [r.to_dict() for r in result]

def get_menu(restaurant_id, food_type=None, is_available=None):
    if restaurant_id not in restaurants:
        raise NotFoundError("Restaurant not found")
    items = [i for i in menu_items.values() if i.restaurant_id == restaurant_id]
    if food_type is not None:
        items = list(filter(lambda i: i.food_type.lower() == food_type.strip().lower(), items))
    if is_available is not None:
        items = list(filter(lambda i: i.is_available == is_available, items))
    return [i.to_dict() for i in items]

def _get_cart(customer_id):
    get_customer(customer_id)                       # 404 if unknown customer
    if customer_id not in carts:
        carts[customer_id] = Cart(customer_id)
    return carts[customer_id]


def _recheck_coupon(cart):
    if cart.coupon is None:
        return None
    subtotal = calculate_subtotal(build_lines(cart))
    if not is_coupon_eligible(subtotal, cart.coupon):
        removed = cart.coupon
        cart.coupon = None
        return f"Coupon {removed} was removed because the cart no longer qualifies"
    return None


def _cart_view(cart, message=None):
    lines = build_lines(cart)
    view = {
        "customer_id": cart.customer_id,
        "restaurant_id": cart.restaurant_id,
        "items": lines,
        "subtotal": calculate_subtotal(lines),
        "coupon": cart.coupon,
    }
    if message:
        view["message"] = message
    return view

def add_to_cart(customer_id, item_id, quantity):
    cart = _get_cart(customer_id)
    item = menu_items.get(item_id)
    if item is None:
        raise NotFoundError("Item not found")
    if not restaurants[item.restaurant_id].is_open:
        raise ConflictError("Restaurant is closed")
    if not item.is_available:
        raise ConflictError("Item is unavailable")
    cart.add_item(item_id, item.restaurant_id, quantity)   # qty, mixed-restaurant, >10 checks
    return _cart_view(cart, _recheck_coupon(cart))

def update_cart_item(customer_id, item_id, quantity):
    cart = _get_cart(customer_id)
    cart.update_item(item_id, quantity)
    return _cart_view(cart, _recheck_coupon(cart))

def remove_cart_item(customer_id, item_id):
    cart = _get_cart(customer_id)
    cart.remove_item(item_id)
    return _cart_view(cart, _recheck_coupon(cart))

def clear_cart(customer_id):
    cart = _get_cart(customer_id)
    cart.clear()
    return _cart_view(cart)

def get_cart(customer_id):
    return _cart_view(_get_cart(customer_id))

def apply_coupon(customer_id, coupon_code):
    cart = _get_cart(customer_id)
    if cart.is_empty():
        raise BusinessRuleError("Cannot apply a coupon to an empty cart")
    code = coupon_code.strip().upper()
    subtotal = calculate_subtotal(build_lines(cart))
    if code not in COUPONS:
        raise BusinessRuleError("Invalid coupon code")
    if not is_coupon_eligible(subtotal, code):
        raise BusinessRuleError("Cart does not qualify for this coupon")
    cart.coupon = code            # replaces any old coupon; only one at a time
    return build_bill(cart)


def get_bill(customer_id):
    cart = _get_cart(customer_id)
    if cart.is_empty():
        raise BusinessRuleError("Cart is empty")
    return build_bill(cart)

LOG_FILE = "orders.log"


def write_log(order, event):
    """Append one line to the log. Returns a warning string if writing fails."""
    line = (f"{datetime.now().isoformat(timespec='seconds')} | "
            f"order_id={order.order_id} | {event} | "
            f"{order.status} | {order.bill['final_amount']}\n")
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line)
    except OSError:
        return "Order saved, but the log entry could not be written"
    return None


def _find_order(order_id):
    order = orders.get(order_id)
    if order is None:
        raise NotFoundError("Order not found")
    return order


def _order_response(order, warning=None):
    result = order.to_dict()
    if warning:
        result["warning"] = warning
    return result

def place_order(customer_id, payment_method):
    get_customer(customer_id)                      # 404 if unknown
    cart = _get_cart(customer_id)
    if cart.is_empty():
        raise BusinessRuleError("Cart is empty")

    method = payment_method.strip().upper() if isinstance(payment_method, str) else None
    processor = get_payment_processor(method)
    if processor is None:
        raise BusinessRuleError("Payment method must be COD or UPI")

    # Re-validate everything: things may have changed since the items were added
    if not restaurants[cart.restaurant_id].is_open:
        raise ConflictError("Restaurant is closed")
    for item_id in cart.get_items():
        item = menu_items.get(item_id)
        if item is None or not item.is_available:
            raise ConflictError(f"Item {item_id} is unavailable")
    bill = build_bill(cart)
    payment_status = processor.process_payment(bill["final_amount"])
    order = Order(customer_id, cart.restaurant_id, bill["items"], bill, method, payment_status)
    orders[order.order_id] = order
    cart.clear()

    warning = write_log(order, "ORDER_PLACED")
    return _order_response(order, warning)

def get_order(order_id):
    return _find_order(order_id).to_dict()


def get_customer_orders(customer_id):
    get_customer(customer_id)
    return [o.to_dict() for o in orders.values() if o.customer_id == customer_id]

def update_order_status(order_id, new_status):
    order = _find_order(order_id)

    if order.status in ("DELIVERED", "CANCELLED"):
        raise ConflictError(f"Order is already {order.status}; no further updates allowed")
    if not isinstance(new_status, str) or new_status.strip().upper() not in ORDER_STATUS_FLOW:
        raise ConflictError("Invalid status (use the cancel endpoint to cancel an order)")

    new_status = new_status.strip().upper()
    next_status = ORDER_STATUS_FLOW[ORDER_STATUS_FLOW.index(order.status) + 1]
    if new_status != next_status:
        raise ConflictError(f"Invalid transition: {order.status} -> {new_status}. "
                            f"Next allowed status is {next_status}")

    order.status = new_status
    if new_status == "DELIVERED" and order.payment_method == "COD":
        order.payment_status = "PAID"

    warning = write_log(order, "STATUS_UPDATED")
    return _order_response(order, warning)

def cancel_order(order_id):
    order = _find_order(order_id)

    if order.status not in ("PLACED", "ACCEPTED"):
        raise ConflictError(f"Cannot cancel an order that is {order.status}")

    order.status = "CANCELLED"
    order.payment_status = "REFUNDED" if order.payment_method == "UPI" else "CANCELLED"

    warning = write_log(order, "ORDER_CANCELLED")
    return _order_response(order, warning)

def read_log():
    """Return all log lines. If the file doesn't exist yet, the log is simply empty."""
    try:
        with open(LOG_FILE, "r") as f:
            return [line.rstrip("\n") for line in f]
    except FileNotFoundError:
        return []

def get_order_log(order_id):
    marker = f"order_id={order_id} "
    return [line for line in read_log() if marker in line]

def get_summary():
    all_orders = list(orders.values())
    delivered = [o for o in all_orders if o.status == "DELIVERED"]
    cancelled = [o for o in all_orders if o.status == "CANCELLED"]
    pending = [o for o in all_orders if o.status not in ("DELIVERED", "CANCELLED")]
    revenue = round(sum(o.bill["final_amount"] for o in delivered), 2)

    return {
        "total_orders": len(all_orders),
        "delivered_orders": len(delivered),
        "cancelled_orders": len(cancelled),
        "pending_orders": len(pending),
        "total_revenue": revenue,
    }