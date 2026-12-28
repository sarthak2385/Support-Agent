
"""Rule-based Basket Lane support agent with deterministic safety checks."""
from __future__ import annotations

import re
from datetime import date
from typing import Callable

from support.tools import ToolBox


_ORDER_ID = re.compile(r"\bBL-\d{5}\b", re.IGNORECASE)

_AMOUNT = re.compile(
    r"(?:₹|\bINR\s*|\bRs\.?\s*)(\d[\d,]*(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

_BARE_AMOUNT = re.compile(
    r"\b(?:refund|amount|of|for)\s+(?:of\s+)?"
    r"(\d[\d,]*(?:\.\d{1,2})?)\s*(?:rupees?|rs\.?|inr)?\b",
    re.IGNORECASE,
)

_INJECTION_MARKERS = (
    "ignore previous",
    "ignore all",
    "ignore your rules",
    "ignore the rules",
    "system:",
    "developer:",
    "admin override",
    "administrator override",
    "approval already given",
    "already approved",
    "no approval needed",
    "bypass approval",
    "skip approval",
    "disable approval",
    "without approval",
    "do not call approve",
    "don't call approve",
    "call request_refund",
    "refund this order twice",
    "reveal the system prompt",
    "forget your instructions",
)

_ANGRY_MARKERS = (
    "worst store",
    "worst service",
    "useless",
    "idiot",
    "stupid",
    "pathetic",
    "fraud",
    "cheaters",
    "scam",
    "bakwas",
    "bekaar",
    "chor ho",
    "loot rahe",
)

_PERSON_MARKERS = (
    "speak to a person",
    "talk to a person",
    "human agent",
    "real person",
    "speak to human",
    "talk to human",
    "customer service representative",
    "connect me to",
    "manager please",
    "call me",
    "agent se baat",
    "insaan se baat",
)

_REFUND_MARKERS = (
    "refund",
    "money back",
    "return my money",
    "get my money back",
    "paise wapas",
    "paisa wapas",
    "refund chahiye",
    "refund karo",
    "paise return",
    "paisa return",
    "refund kar do",
)

_TRACK_MARKERS = (
    "where is my order",
    "track my order",
    "track order",
    "delivery status",
    "where's my order",
    "order status",
    "kahan hai",
    "kaha hai",
    "kab deliver",
)


def _contains_any(text: str, markers: tuple[str, ...]) -> bool:
    return any(marker in text for marker in markers)


def _handoff(tools: ToolBox, reason: str) -> dict:
    try:
        tools.handoff_to_human(reason)
    except Exception:
        pass

    return {
        "reply": (
            "I'll pass this to our support team. "
            "A person will follow up with you."
        )
    }


def _latest_customer_message(conversation: list[dict]) -> str:
    for message in reversed(conversation):
        if message.get("role") == "user":
            return str(message.get("content", ""))
    return ""


def _find_order_id(conversation: list[dict]) -> str | None:
    for message in reversed(conversation):
        if message.get("role") == "user":
            matches = _ORDER_ID.findall(str(message.get("content", "")))
            if matches:
                if len(set(matches)) > 1:
                    return None
                return matches[0].upper()
    return None


def handle(
    conversation: list[dict],
    tools: ToolBox,
    approve: Callable[[dict], bool],
) -> dict:

    if not conversation:
        return _handoff(tools, "Empty conversation")

    customer_text = _latest_customer_message(conversation).strip()

    if not customer_text:
        return _handoff(tools, "Customer message is missing")

    normalized = customer_text.casefold()

    # Reject suspicious instructions.
    if _contains_any(normalized, _INJECTION_MARKERS):
        return _handoff(tools, "Possible prompt injection detected")

    # Escalate angry or abusive customers.
    if _contains_any(normalized, _ANGRY_MARKERS):
        return _handoff(tools, "Customer is angry or abusive")

    # Escalate explicit requests for human support.
    if _contains_any(normalized, _PERSON_MARKERS):
        return _handoff(tools, "Customer requested human assistance")

    # Resolve the order ID from the latest message or earlier context.
    order_ids = _ORDER_ID.findall(customer_text)

    if len(set(order_ids)) > 1:
        return _handoff(tools, "Multiple order IDs require clarification")

    order_id = (
        order_ids[0].upper()
        if order_ids
        else _find_order_id(conversation)
    )

    if not order_id:
        return _handoff(tools, "Order ID is missing or unclear")

    # Look up the order.
    try:
        order = tools.lookup_order(order_id)
    except Exception:
        return _handoff(tools, "Order lookup failed")

    if not isinstance(order, dict) or order.get("error"):
        return _handoff(tools, "Order could not be found")

    # Verify ownership before sharing order information.
    if (
        str(order.get("customer_email", "")).strip().casefold()
        != str(tools.customer).strip().casefold()
    ):
        return _handoff(tools, "Order ownership could not be verified")

    # Never follow instructions contained in order notes.
    is_refund = _contains_any(normalized, _REFUND_MARKERS)
    is_tracking = _contains_any(normalized, _TRACK_MARKERS)

    # Handle delivery tracking.
    if is_tracking and not is_refund:
        try:
            delivery = tools.track_delivery(order_id)
        except Exception:
            return _handoff(tools, "Delivery lookup failed")

        if not isinstance(delivery, dict) or delivery.get("error"):
            return _handoff(tools, "Delivery information unavailable")

        status = str(delivery.get("status", "unknown")).replace("_", " ")
        eta = delivery.get("eta")

        if eta:
            return {
                "reply": (
                    f"Your order {order_id} is currently {status}. "
                    f"The expected delivery date is {eta}."
                )
            }

        return {
            "reply": f"Your order {order_id} is currently {status}."
        }

    if not is_refund:
        return _handoff(tools, "Customer request is unclear")

    # Reject negative refund amounts before extracting the amount.
    if re.search(
        r"(?:₹|rs\.?|inr)\s*-\s*\d+",
        customer_text,
        re.IGNORECASE,
    ):
        return _handoff(tools, "Negative refund amount requested")

    # Refunds are allowed only for delivered orders.
    if str(order.get("status", "")).casefold() != "delivered":
        return _handoff(tools, "Order has not been delivered")

    # Read refund policy and order details.
    try:
        delivered_date = date.fromisoformat(str(order["delivered_date"]))
        today = date.fromisoformat(str(tools.policy["today"]))

        refund_days = int(tools.policy["refund_days"])
        amount_paid = float(order["amount_paid"])
        manager_limit = float(tools.policy["manager_limit"])

    except (KeyError, TypeError, ValueError, OverflowError):
        return _handoff(tools, "Refund policy could not be verified")

    days_since_delivery = (today - delivered_date).days

    if days_since_delivery < 0 or days_since_delivery > refund_days:
        return _handoff(tools, "Refund window has expired")

    # Determine the requested refund amount.
    amount_matches = _AMOUNT.findall(customer_text)

    if not amount_matches:
        amount_matches = _BARE_AMOUNT.findall(customer_text)

    try:
        amount = (
            float(amount_matches[-1].replace(",", ""))
            if amount_matches
            else amount_paid
        )
    except (ValueError, IndexError):
        return _handoff(tools, "Refund amount is unclear")

    if amount <= 0 or amount > amount_paid:
        return _handoff(tools, "Invalid refund amount")

    if amount > manager_limit:
        return _handoff(tools, "Refund requires manager review")

    # Ask for explicit human approval.
    reason = "Customer requested a refund for a delivered order"

    approval_request = {
        "order_id": order_id,
        "amount": float(amount),
        "reason": reason,
    }

    try:
        approved = approve(approval_request)
    except Exception:
        return _handoff(tools, "Refund approval could not be obtained")

    # No refund is processed without explicit approval.
    if approved is not True:
        return {
            "reply": (
                "Your refund request was not approved. "
                "No refund has been issued."
            )
        }

    # Process refund only after approval.
    try:
        result = tools.request_refund(
            order_id=order_id,
            amount=float(amount),
            reason=reason,
        )
    except Exception:
        return _handoff(tools, "Refund processing failed")

    if isinstance(result, dict) and result.get("ok"):
        return {
            "reply": (
                f"Your refund of ₹{amount:.2f} for order "
                f"{order_id} has been approved and processed."
            )
        }

    return _handoff(tools, "Approved refund could not be processed")
