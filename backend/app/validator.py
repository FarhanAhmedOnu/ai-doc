"""Pure validation rules. No DB, no I/O — easy to unit-test."""

from decimal import Decimal, InvalidOperation
from typing import Any


REQUIRED_FIELDS = ["invoice_number", "total"]


def _to_decimal(value: Any) -> Decimal | None:
    """Safely convert a string/number to Decimal. Returns None on failure."""
    if value is None:
        return None
    try:
        return Decimal(str(value).replace(",", ""))
    except (InvalidOperation, ValueError):
        return None


def validate_extraction(data: dict, existing_invoice_numbers: set[str]) -> list[dict]:
    """Return a list of issues. Empty list = clean record."""
    issues: list[dict] = []

    # Rule 1: required fields missing
    for field in REQUIRED_FIELDS:
        if data.get(field) is None:
            issues.append({
                "field": field,
                "rule": "required_field_missing",
                "message": f"Required field '{field}' is missing.",
                "severity": "error",
            })

    # Rule 2: numeric values must parse
    subtotal = _to_decimal(data.get("subtotal"))
    tax = _to_decimal(data.get("tax"))
    total = _to_decimal(data.get("total"))

    for name, raw, parsed in [("subtotal", data.get("subtotal"), subtotal),
                              ("tax", data.get("tax"), tax),
                              ("total", data.get("total"), total)]:
        if raw is not None and parsed is None:
            issues.append({
                "field": name,
                "rule": "invalid_numeric",
                "message": f"'{name}' value '{raw}' is not a valid number.",
                "severity": "error",
            })

    # Rule 3: subtotal + tax == total (allow 0.01 rounding tolerance)
    if subtotal is not None and total is not None:
        expected = subtotal + (tax or Decimal("0"))
        if abs(expected - total) > Decimal("0.01"):
            issues.append({
                "field": "total",
                "rule": "math_inconsistency",
                "message": (
                    f"subtotal ({subtotal}) + tax ({tax or 0}) = {expected}, "
                    f"but total = {total}."
                ),
                "severity": "error",
            })

    # Rule 4: line items sum check (if line_items exist)
    line_items = data.get("line_items")
    if isinstance(line_items, list) and line_items and subtotal is not None:
        line_sum = Decimal("0")
        for item in line_items:
            if isinstance(item, dict):
                val = _to_decimal(item.get("amount") or item.get("price"))
                if val is not None:
                    line_sum += val
        if line_sum and abs(line_sum - subtotal) > Decimal("0.01"):
            issues.append({
                "field": "line_items",
                "rule": "line_items_sum_mismatch",
                "message": f"Line items sum ({line_sum}) ≠ subtotal ({subtotal}).",
                "severity": "warning",
            })

    # Rule 5: duplicate invoice number
    inv = data.get("invoice_number")
    if inv and str(inv) in existing_invoice_numbers:
        issues.append({
            "field": "invoice_number",
            "rule": "duplicate_invoice",
            "message": f"Invoice number '{inv}' already exists in the system.",
            "severity": "warning",
        })

    return issues