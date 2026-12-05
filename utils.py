from data import menu_items, COUPONS

DELIVERY_FEE = 40
FREE_DELIVERY_THRESHOLD = 500
PACKAGING_FEE = 20
TAX_RATE = 0.05

def line_total(price, qty):
    return price * qty


def calculate_subtotal(lines):
    return sum(line["line_total"] for line in lines)


def calculate_delivery(subtotal):
    return DELIVERY_FEE if subtotal < FREE_DELIVERY_THRESHOLD else 0


def calculate_packaging():
    return PACKAGING_FEE


def calculate_tax(subtotal, discount):
    return round((subtotal - discount) * TAX_RATE, 2)


def calculate_final(subtotal, discount, tax, delivery, packaging):
    return round(subtotal - discount + tax + delivery + packaging, 2)

def is_coupon_eligible(subtotal, coupon_code):
    rule = COUPONS.get(coupon_code)
    if rule is None:
        return False
    return subtotal >= rule["min_subtotal"]


def calculate_discount(subtotal, coupon_code):
    if coupon_code is None or not is_coupon_eligible(subtotal, coupon_code):
        return 0
    rule = COUPONS[coupon_code]
    if rule["type"] == "PERCENTAGE":
        discount = subtotal * rule["value"] / 100
        if rule["max_discount"] is not None:
            discount = min(discount, rule["max_discount"])
    else:
        discount = rule["value"]
    return round(discount, 2)


def build_lines(cart):
    lines = []
    for item_id, qty in cart.get_items().items():
        item = menu_items[item_id]
        lines.append({
            "item_id": item_id,
            "name": item.name,
            "price": item.price,
            "quantity": qty,
            "line_total": line_total(item.price, qty),
        })
    return lines

def build_bill(cart):
    lines = build_lines(cart)
    subtotal = calculate_subtotal(lines)
    discount = calculate_discount(subtotal, cart.coupon)
    tax = calculate_tax(subtotal, discount)
    delivery = calculate_delivery(subtotal)
    packaging = calculate_packaging()
    final = calculate_final(subtotal, discount, tax, delivery, packaging)
    return {
        "items": lines,
        "subtotal": subtotal,
        "coupon": cart.coupon,
        "discount": discount,
        "tax": tax,
        "delivery_fee": delivery,
        "packaging_fee": packaging,
        "final_amount": final,
    }


