from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class FootballMatch(BaseModel):
    id: str
    home_team: str
    away_team: str
    league: str
    match_date: datetime
    home_odds: Optional[float] = None
    draw_odds: Optional[float] = None
    away_odds: Optional[float] = None
    source: str
    scraped_at: datetime = Field(default_factory=datetime.now)


class APIKeyCreate(BaseModel):
    name: str
    description: Optional[str] = None


class APIKeyResponse(BaseModel):
    api_key: str
    secret_key: str
    name: str
    created_at: datetime
    message: str = "Store the secret key securely. It will not be shown again."


class APIKeyInfo(BaseModel):
    api_key: str
    name: str
    created_at: datetime
    description: Optional[str] = None


class MatchQuery(BaseModel):
    league: Optional[str] = None
    team: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
