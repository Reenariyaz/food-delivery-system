from exceptions import BusinessRuleError, ConflictError
from abc import ABC, abstractmethod

class Customer:
    def __init__(self, customer_id, name, mobile, address):
        # Validate first, then assign
        self.validate_name(name)
        self.validate_mobile(mobile)
        self.validate_address(address)
        self.customer_id = customer_id
        self.name = name.strip()
        self.mobile = mobile
        self.address = address.strip()

    @staticmethod
    def validate_mobile(mobile):
        if not isinstance(mobile, str):
            raise ValueError("Mobile must be a string of 10 digits")
        if not (mobile.isascii() and mobile.isdigit() and len(mobile) == 10):
            raise ValueError("Mobile number must be exactly 10 digits")

    @staticmethod
    def validate_name(name):
        if len(name.strip()) < 3:
            raise ValueError("Name must have at least 3 characters")

    @staticmethod
    def validate_address(address):
        if not address.strip():
            raise ValueError("Address must not be blank")

    def to_dict(self):
        return {"customer_id": self.customer_id, "name": self.name,
                "mobile": self.mobile, "address": self.address}

class Restaurant:
    def __init__(self, restaurant_id, name, cuisine, is_open):
        self.restaurant_id = restaurant_id
        self.name = name
        self.cuisine = cuisine
        self.is_open = is_open

    def to_dict(self):
        return {
            "restaurant_id": self.restaurant_id,
            "name": self.name,
            "cuisine": self.cuisine,
            "is_open": self.is_open,
        }


class MenuItem:
    def __init__(self, item_id, restaurant_id, name, price, food_type, is_available):
        self.item_id = item_id
        self.restaurant_id = restaurant_id
        self.name = name
        self.price = price
        self.food_type = food_type
        self.is_available = is_available

    def to_dict(self):
        return {
            "item_id": self.item_id,
            "restaurant_id": self.restaurant_id,
            "name": self.name,
            "price": self.price,
            "food_type": self.food_type,
            "is_available": self.is_available,
        }

class Cart:
    def __init__(self, customer_id):
        self.customer_id = customer_id
        self.restaurant_id = None
        self.coupon = None
        self.__items = {}

    @staticmethod
    def validate_quantity(quantity):
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise BusinessRuleError("Quantity must be an integer")
        if quantity < 1 or quantity > 10:
            raise BusinessRuleError("Quantity must be between 1 and 10")

    def add_item(self, item_id, restaurant_id, quantity):
        self.validate_quantity(quantity)
        if self.restaurant_id is not None and self.restaurant_id != restaurant_id:
            raise ConflictError("Cart can contain items from only one restaurant")
        new_qty = self.__items.get(item_id, 0) + quantity
        if new_qty > 10:
            raise BusinessRuleError("Total quantity per item cannot exceed 10")
        self.restaurant_id = restaurant_id
        self.__items[item_id] = new_qty

    def update_item(self, item_id, quantity):
        self.validate_quantity(quantity)
        if item_id not in self.__items:
            raise BusinessRuleError("The item is not in the cart")
        else:
            self.__items[item_id]=quantity

    def clear(self):
        self.__items = {}
        self.restaurant_id = None
        self.coupon = None

    def remove_item(self, item_id):
        if item_id not in self.__items:
            raise BusinessRuleError("The item is not in the cart")
        del self.__items[item_id]
        if not self.__items:
            self.clear()

    def get_items(self):
        return dict(self.__items)

    def is_empty(self):
        return len(self.__items) == 0

    def to_dict(self):
        return {"customer_id": self.customer_id,
                "restaurant_id": self.restaurant_id,
                "items": dict(self.__items),
                "coupon": self.coupon}

class Order:
    _next_id = 1   #private variable
    @classmethod
    def generate_id(cls):
        order_id = cls._next_id
        cls._next_id += 1
        return order_id
    def __init__(self, customer_id, restaurant_id, items, bill, payment_method, payment_status):
        self.order_id = Order.generate_id()
        self.customer_id = customer_id
        self.restaurant_id = restaurant_id
        self.items = items
        self.bill = bill
        self.payment_method = payment_method
        self.payment_status = payment_status
        self.status = "PLACED"

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "restaurant_id": self.restaurant_id,
            "items": self.items,
            "bill": self.bill,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "status": self.status,
        }
class Payment(ABC):
    @abstractmethod
    def process_payment(self, amount):
        """Return the initial payment status for this payment method."""
        pass

class CODPayment(Payment):
    def process_payment(self, amount):
        return "PENDING"


class UPIPayment(Payment):
    def process_payment(self, amount):
        return "PAID"

def get_payment_processor(method):
    processors = {"COD": CODPayment, "UPI": UPIPayment}
    if not isinstance(method, str) or method not in processors:
        return None
    return processors[method]()