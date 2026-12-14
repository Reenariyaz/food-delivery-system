from pydantic import BaseModel, Field, StrictInt, StrictStr, field_validator

from models import Customer


class CustomerCreate(BaseModel):
    customer_id: StrictInt = Field(..., gt=0)
    name: StrictStr
    mobile: StrictStr
    address: StrictStr

    # Reuse the validators you already wrote in models.py.
    # A ValueError inside a validator becomes a 422 automatically.
    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        Customer.validate_name(value)
        return value

    @field_validator("mobile")
    @classmethod
    def check_mobile(cls, value):
        Customer.validate_mobile(value)
        return value

    @field_validator("address")
    @classmethod
    def check_address(cls, value):
        Customer.validate_address(value)
        return value


class CartAddRequest(BaseModel):
    item_id: StrictInt = Field(..., gt=0)
    quantity: StrictInt = Field(..., ge=1, le=10)


class CartUpdateRequest(BaseModel):
    item_id: StrictInt = Field(..., gt=0)
    quantity: StrictInt = Field(..., ge=1, le=10)


class CartRemoveRequest(BaseModel):
    item_id: StrictInt = Field(..., gt=0)


class CouponRequest(BaseModel):
    coupon_code: StrictStr


class OrderCreate(BaseModel):
    customer_id: StrictInt = Field(..., gt=0)
    payment_method: StrictStr


class StatusUpdate(BaseModel):
    status: StrictStr