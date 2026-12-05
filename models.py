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

