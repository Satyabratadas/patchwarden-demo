from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

from .models import CheckoutRequest, Order, PaymentResult
from .payments import charge
from .store import create_order, get_order, reserve_item

app = FastAPI(title="checkout-demo")


@app.post("/checkout", response_model=Order)
def checkout(request: CheckoutRequest) -> Order:
    reserve_item(request.sku)
    response = charge(request.amount, request.idempotency_key, request.provider_mode)
    try:
        result = PaymentResult.model_validate(response)
    except ValidationError:
        # Handle malformed provider responses
        return create_order(request.order_id, "failed")
    if result.status == "declined":
        return create_order(request.order_id, "failed")
    return create_order(request.order_id, "completed", result.charge_id)
