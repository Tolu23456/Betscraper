
from typing import List
from pydantic import BaseModel


class BettingSite(BaseModel):
    id: str
    name: str
    url: str
    enabled: bool = True
    selector_hints: dict = {}  # AI learns and stores selectors here


class AIConfig:
    """Configuration for AI-based scraping"""
    OPENAI_MODEL = "gpt-4o-mini"
    MAX_RETRIES = 3
    CONFIDENCE_THRESHOLD = 0.7
