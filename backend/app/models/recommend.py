from pydantic import BaseModel, Field

from app.models.types import Drink, WeatherContext


class RecommendPreferences(BaseModel):
    avoid_caffeine: bool = False
    prefer_iced: bool = False


class RecommendRequest(BaseModel):
    mood_text: str = Field(min_length=1, max_length=500)
    location_query: str = Field(min_length=1, max_length=120)
    preferences: RecommendPreferences | None = None


class RecommendationItem(BaseModel):
    drink: Drink
    score: float
    reason: str


class RecommendResponse(BaseModel):
    weather: WeatherContext
    recommendations: list[RecommendationItem]
