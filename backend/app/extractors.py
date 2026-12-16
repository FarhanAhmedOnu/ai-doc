import io
import json
import logging
from pathlib import Path

import pandas as pd

from app.llm import chat

logger = logging.getLogger(__name__)


def _decode_text_bytes(raw: bytes) -> str:
    """Handle UTF-16, UTF-8 BOM, Windows-1252, and fallback safely."""

    # UTF-16 LE/BE BOM
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        try:
            return raw.decode("utf-16")
        except UnicodeDecodeError:
            pass

    # UTF-8 BOM
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig", errors="replace")

    # Normal attempts
    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue

    # Last resort: never crash
    return raw.decode("latin-1", errors="replace")


def _clean_json_text(text: str) -> str:
    cleaned = text.strip()

    # Remove markdown fences like:
    # ```json
    # {...}
    # ```
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        cleaned = "\n".join(lines).strip()

    return cleaned


def parse_llm_json(raw_reply: str) -> dict:
    """Parse LLM output into JSON. If invalid, return error + raw reply."""

    cleaned = _clean_json_text(raw_reply)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try to extract the first {...} block if the model added extra text
    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            pass

    return {
        "error": "LLM did not return valid JSON",
        "raw_reply": raw_reply,
    }


def extract_from_csv(file_path: Path) -> dict:
    logger.info("Extracting data from CSV: %s", file_path)

    raw = file_path.read_bytes()
    text = _decode_text_bytes(raw)

    try:
        df = pd.read_csv(io.StringIO(text))
        document_text = df.to_string(index=False)
    except Exception as exc:
        logger.warning("pandas could not parse CSV as table: %s. Falling back to raw text.", exc)
        document_text = text

    if not document_text.strip():
        return {"error": "Empty CSV"}

    messages = [
        {
            "role": "system",
            "content": (
                "You are a strict invoice data extraction assistant. "
                "Reply with ONLY valid JSON. No markdown. No explanations. "
                "Extract these fields if present: invoice_number, invoice_date, "
                "supplier_name, customer_name, subtotal, tax, total, currency, "
                "line_items. If a field is missing, use null."
            ),
        },
        {
            "role": "user",
            "content": f"Extract invoice data from this document text:\n\n{document_text}",
        },
    ]

    raw_reply = chat(messages, temperature=0.1)
    logger.info("Raw LLM reply: %s", raw_reply)

    return parse_llm_json(raw_reply)