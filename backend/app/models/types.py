from typing import Literal

from pydantic import BaseModel, Field


CaffeineLevel = Literal["none", "low", "med", "high"]
SweetnessLevel = Literal["low", "med", "high"]
IntensityLevel = Literal["light", "med", "bold"]
ServedType = Literal["hot", "iced", "blended"]
CategoryType = Literal["coffee", "tea", "frappuccino", "refresher"]


class Drink(BaseModel):
    id: str
    name: str
    category: CategoryType
    served: ServedType
    caffeine: CaffeineLevel
    sweetness: SweetnessLevel
    intensity: IntensityLevel
    flavor_notes: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    allergens: list[str] | None = None


class WeatherContext(BaseModel):
    location_name: str
    temp_f: float
    feels_like_f: float
    condition_text: str

    is_cold: bool
    is_hot: bool
    is_rainy: bool
    is_snowy: bool
    is_clear: bool
