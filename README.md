# Food Delivery Management System

A Python capstone project (AI School of India, Batch 102): a synchronous FastAPI
service for restaurants, menus, carts, billing, orders and transaction logging.
All data is in memory (lists and dictionaries) and all sample data is fictional.

## Features
- Customer registration with validation (name, 10-digit mobile, address)
- Restaurant and menu browsing with filters
- Cart with single-restaurant rule, quantity limits and coupons (SAVE10, FLAT50)
- Server-side bill calculation (discount, tax, delivery, packaging)
- Orders with COD and simulated UPI payment
- Status tracking, cancellation rules and refunds
- Append-only text log (`orders.log`) and a summary report

## Project structure
```
food-delivery-system/
  main.py           # FastAPI routes and error translation
  models.py         # Customer, Restaurant, MenuItem, Cart, Order, Payment classes
  schemas.py        # Pydantic request models
  services.py       # Business operations
  data.py           # Seed data and in-memory state
  utils.py          # Billing helpers
  exceptions.py     # Custom exceptions
  test_api.py       # Automated scenario checks
  TEST_RESULTS.md   # Recorded manual test results
  sample_log_excerpt.txt
  requirements.txt
  README.md
  .gitignore
```

## Setup
```
git clone https://github.com/Reenariyaz/food-delivery-system.git
cd food-delivery-system
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
python -m pip install -r requirements.txt
```

## Run
```
python -m uvicorn main:app --reload
```
Open http://127.0.0.1:8000/docs for Swagger UI. Use a single worker. Saving a
source file while `--reload` is on restarts the server and resets the in-memory data.

## Optional: automated checks
```
python -m pip install httpx
python test_api.py
```

## Endpoints
| Method and route | Body | Success |
|---|---|---|
| GET /home | none | 200 |
| POST /customers | `{"customer_id":1,"name":"Ravi Kumar","mobile":"9000000001","address":"Sample Address"}` | 201 |
| GET /customers/{customer_id} | none | 200 |
| GET /restaurants?cuisine=&is_open= | none | 200 |
| GET /restaurants/{restaurant_id}/menu?food_type=&is_available= | none | 200 |
| GET /cart/{customer_id} | none | 200 |
| POST /cart/{customer_id}/add | `{"item_id":1001,"quantity":2}` | 200 |
| POST /cart/{customer_id}/update | `{"item_id":1001,"quantity":3}` | 200 |
| POST /cart/{customer_id}/remove | `{"item_id":1001}` | 200 |
| POST /cart/{customer_id}/clear | none | 200 |
| POST /cart/{customer_id}/coupon | `{"coupon_code":"SAVE10"}` | 200 |
| GET /cart/{customer_id}/bill | none | 200 |
| POST /orders | `{"customer_id":1,"payment_method":"UPI"}` | 201 |
| GET /orders/{order_id} | none | 200 |
| GET /customers/{customer_id}/orders | none | 200 |
| POST /orders/{order_id}/status | `{"status":"ACCEPTED"}` | 200 |
| POST /orders/{order_id}/cancel | none | 200 |
| GET /reports/summary | none | 200 |

## Business rules
- **Bill:** subtotal, minus discount, plus 5% tax on the discounted amount, plus
  delivery (40 if subtotal is below 500, else free; decided before discount),
  plus packaging (20).
- **Coupons:** SAVE10 = 10% up to 100 off, subtotal at least 300.
  FLAT50 = 50 off, subtotal at least 500. One coupon per cart; a new valid coupon
  replaces the old one. If a cart change makes the coupon ineligible, it is removed
  and the response says so.
- **Cart:** one restaurant per cart; quantity 1 to 10 per item.
- **Status flow:** PLACED, ACCEPTED, PREPARING, OUT_FOR_DELIVERY, DELIVERED.
  Only the next status is allowed. DELIVERED and CANCELLED are final.
- **Cancellation:** only PLACED or ACCEPTED orders. UPI becomes REFUNDED, COD becomes CANCELLED.
- **Payments:** COD starts PENDING and becomes PAID on delivery. UPI is a simulated success (PAID).
- **Report:** revenue counts DELIVERED orders only; pending means any non-final status.

## Error codes
| Code | Meaning |
|---|---|
| 422 | Invalid types, missing fields, or constraint failures (for example quantity 0, 11 or 1.5) |
| 400 | Invalid business operation (empty cart, bad coupon, quantity over 10 in total) |
| 404 | Customer, restaurant, item or order not found |
| 409 | Conflict (duplicate customer, unavailable item, closed restaurant, mixed-restaurant cart, invalid status change) |

## Design notes
- Classes with constructors and `to_dict()`; private cart items with controlled methods;
  class variable and class method for order IDs; static validation methods;
  abstract `Payment` class with `CODPayment` and `UPIPayment`.
- Orders store snapshots of item names and prices at checkout.
- Coupon codes, payment methods and statuses are trimmed and upper-cased.
- Validation order: Pydantic (422), then business rules (400, 404, 409).

## Logging
Each order creation, status update and cancellation appends one line to `orders.log`
(timestamp, order ID, event, status, amount). No personal details are logged.
If the file cannot be written, the response includes a warning and the order is kept.
The log is not cleared on restart, and order IDs restart at 1 each run, so IDs can repeat.
See `sample_log_excerpt.txt`.

## Testing
Results for the mandatory scenarios are in `TEST_RESULTS.md`.

## Limitations
In-memory storage only (data resets on restart), no authentication, simulated payments,
single worker, fictional data.