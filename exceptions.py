class NotFoundError(Exception):
    """Raised when a customer, restaurant, item or order does not exist (HTTP 404)."""
    pass


class BusinessRuleError(Exception):
    """Raised when a business operation is invalid, e.g. empty cart, bad coupon (HTTP 400)."""
    pass


class ConflictError(Exception):
    """Raised on conflicts, e.g. duplicate customer, unavailable item, invalid status change (HTTP 409)."""
    pass