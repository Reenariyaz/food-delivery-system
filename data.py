from models import Restaurant, MenuItem

restaurants = {
    101: Restaurant(101, "Spice Kitchen", "Indian", True),
    102: Restaurant(102, "Pizza Corner", "Italian", True),
    103: Restaurant(103, "Green Bowl", "Healthy", False)
}

menu_items = {
    1001: MenuItem(1001, 101, "Chicken Biryani", 220, "Non-veg", True),
    1002: MenuItem(1002, 101, "Paneer Biryani", 180, "Veg", True),
    1003: MenuItem(1003, 101, "Gulab Jamun", 60, "Veg", True),

    2001: MenuItem(2001, 102, "Margherita Pizza", 250, "Veg", True),
    2002: MenuItem(2002, 102, "Garlic Bread", 120, "Veg", True),
    2003: MenuItem(2003, 102, "Chicken Pizza", 320, "Non-veg", False),

    3001: MenuItem(3001, 103, "Veg Salad", 150, "Veg", True)
}

# One cart per customer, keyed by customer_id
customers = {}

# One cart per customer, keyed by customer_id
carts = {}

# Orders keyed by order_id
orders = {}

ALLOWED_PAYMENT_METHODS = ("COD", "UPI")


ORDER_STATUS_FLOW = (
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
)


COUPONS = {
    "SAVE10": {"type": "PERCENTAGE", "value": 10, "min_subtotal": 300, "max_discount": 100},
    "FLAT50": {"type": "FLAT", "value": 50, "min_subtotal": 500, "max_discount": None},
}


cuisines = {r.cuisine for r in restaurants.values()}

PACKAGING_FEE = 20
DELIVERY_FEE = 40
FREE_DELIVERY_THRESHOLD = 500
TAX_RATE = 0.05