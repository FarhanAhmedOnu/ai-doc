from app.extractors import _decode_text_bytes, parse_llm_json


def test_decode_utf16_bom_csv():
    raw = "InvoiceNo,Total\n123,500.00".encode("utf-16")
    decoded = _decode_text_bytes(raw)
    assert decoded.startswith("InvoiceNo")


def test_parse_llm_json_handles_markdown_fence():
    result = parse_llm_json('```json\n{"total": 10}\n```')
    assert result == {"total": 10}


def test_parse_llm_json_handles_extra_text():
    result = parse_llm_json('Here is the result: {"total": 10}. Done.')
    assert result == {"total": 10}