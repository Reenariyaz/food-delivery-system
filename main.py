from typing import Optional

from fastapi import FastAPI, HTTPException, Path

import services
from exceptions import NotFoundError, BusinessRuleError, ConflictError
from schemas import (CustomerCreate, CartAddRequest, CartUpdateRequest, CartRemoveRequest, CouponRequest, OrderCreate, StatusUpdate)

app = FastAPI(title="Food Delivery Management System")


def handle(func, *args):
    """Call a service function and translate our exceptions to HTTP errors."""
    try:
        return func(*args)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except BusinessRuleError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))

@app.get("/home")
def home():
    return {"message": "Welcome to the Food Delivery Management System"}


@app.post("/customers", status_code=201)
def create_customer(body: CustomerCreate):
    customer = handle(services.register_customer,
                      body.customer_id, body.name, body.mobile, body.address)
    return customer.to_dict()


@app.get("/customers/{customer_id}")
def get_customer(customer_id: int = Path(..., gt=0)):
    return handle(services.get_customer, customer_id).to_dict()


@app.get("/restaurants")
def list_restaurants(cuisine: Optional[str] = None, is_open: Optional[bool] = None):
    return handle(services.list_restaurants, cuisine, is_open)


@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: int = Path(..., gt=0),
             food_type: Optional[str] = None,
             is_available: Optional[bool] = None):
    return handle(services.get_menu, restaurant_id, food_type, is_available)

@app.get("/cart/{customer_id}")
def get_cart(customer_id: int = Path(..., gt=0)):
    return handle(services.get_cart, customer_id)


@app.post("/cart/{customer_id}/add")
def add_to_cart(body: CartAddRequest, customer_id: int = Path(..., gt=0)):
    return handle(services.add_to_cart, customer_id, body.item_id, body.quantity)


@app.post("/cart/{customer_id}/update")
def update_cart(body: CartUpdateRequest, customer_id: int = Path(..., gt=0)):
    return handle(services.update_cart_item, customer_id, body.item_id, body.quantity)


@app.post("/cart/{customer_id}/remove")
def remove_from_cart(body: CartRemoveRequest, customer_id: int = Path(..., gt=0)):
    return handle(services.remove_cart_item, customer_id, body.item_id)


@app.post("/cart/{customer_id}/clear")
def clear_cart(customer_id: int = Path(..., gt=0)):
    return handle(services.clear_cart, customer_id)


@app.post("/cart/{customer_id}/coupon")
def apply_coupon(body: CouponRequest, customer_id: int = Path(..., gt=0)):
    return handle(services.apply_coupon, customer_id, body.coupon_code)


@app.get("/cart/{customer_id}/bill")
def get_bill(customer_id: int = Path(..., gt=0)):
    return handle(services.get_bill, customer_id)


@app.post("/orders", status_code=201)
def place_order(body: OrderCreate):
    return handle(services.place_order, body.customer_id, body.payment_method)


@app.get("/orders/{order_id}")
def get_order(order_id: int = Path(..., gt=0)):
    return handle(services.get_order, order_id)


@app.get("/customers/{customer_id}/orders")
def get_customer_orders(customer_id: int = Path(..., gt=0)):
    return handle(services.get_customer_orders, customer_id)


@app.post("/orders/{order_id}/status")
def update_status(body: StatusUpdate, order_id: int = Path(..., gt=0)):
    return handle(services.update_order_status, order_id, body.status)


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int = Path(..., gt=0)):
    return handle(services.cancel_order, order_id)


@app.get("/reports/summary")
def report_summary():
    return handle(services.get_summary)

@app.get("/reports/log")
def report_log():
    return {"log": services.read_log()}

