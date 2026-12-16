import json
import logging
from pathlib import Path
import pandas as pd

from app.llm import chat

logger = logging.getLogger(__name__)

def extract_from_csv(file_path: Path) -> dict:
    """Reads a CSV, asks Qwen to extract JSON, and parses the result."""
    logger.info(f"Extracting data from CSV: {file_path}")
    
    # 1. Read the CSV using pandas
    df = pd.read_csv(file_path)
    # Convert the dataframe to a string representation for the LLM
    text_content = df.to_string(index=False)
    
    if not text_content.strip():
        return {"error": "Empty CSV"}

    # 2. Prepare messages
    messages = [
        {"role": "system", "content": "You are a strict JSON extraction bot. Reply ONLY with valid JSON."},
        {"role": "user", "content": f"Extract invoice data from this text:\n\n{text_content}"}
    ]

    # 3. Call LM Studio
    raw_reply = chat(messages, temperature=0.1)
    logger.info(f"Raw LLM reply: {raw_reply}")
    
    # 4. Clean up the reply (sometimes LLMs wrap JSON in ```json ... ```)
    cleaned = raw_reply.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

    # 5. Parse JSON
    try:
        data = json.loads(cleaned)
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM JSON reply: {e}")
        return {"error": "LLM failed to produce valid JSON", "raw_reply": raw_reply}