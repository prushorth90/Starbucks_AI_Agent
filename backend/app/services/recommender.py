from __future__ import annotations

import re

from app.models.recommend import RecommendPreferences, RecommendationItem
from app.models.types import Drink, WeatherContext


def _signals_from_mood(text: str) -> set[str]:
    t = text.lower()
    signals: set[str] = set()

    def has_any(words: list[str]) -> bool:
        return any(w in t for w in words)

    if has_any(["study", "focus", "exam", "deadline", "work", "coding", "cram"]):
        signals.add("needs_focus")
    if has_any(["sluggish", "tired", "sleepy", "exhausted", "low energy", "groggy"]):
        signals.add("needs_energy")
    if has_any(["cozy", "cold", "rainy", "comfort", "warm", "snuggle"]):
        signals.add("wants_cozy")
    if has_any(["hot", "heat", "sweaty", "summer", "refresh", "refreshing"]):
        signals.add("wants_refreshing")
    if has_any(["stressed", "anxious", "overwhelmed"]):
        signals.add("stressed")
    if has_any(["treat", "dessert", "sweet", "reward"]):
        signals.add("treat_yourself")

    if re.search(r"\bdecaf\b|\bno caffeine\b", t):
        signals.add("avoid_caffeine")
    if re.search(r"\biced\b|\bcold drink\b", t):
        signals.add("prefer_iced")

    return signals


def _caffeine_score(level: str) -> float:
    return {"none": 0.0, "low": 0.4, "med": 0.7, "high": 1.0}.get(level, 0.0)


def _served_score(served: str, weather: WeatherContext) -> float:
    if weather.is_cold or weather.is_rainy or weather.is_snowy:
        return {"hot": 1.0, "iced": 0.4, "blended": 0.2}.get(served, 0.0)
    if weather.is_hot:
        return {"iced": 1.0, "blended": 0.9, "hot": 0.2}.get(served, 0.0)
    return {"hot": 0.8, "iced": 0.8, "blended": 0.6}.get(served, 0.0)


def _mood_fit(drink: Drink, signals: set[str]) -> float:
    score = 0.0

    if "needs_focus" in signals or "needs_energy" in signals:
        score += 0.9 * _caffeine_score(drink.caffeine)
        score += 0.3 * {"bold": 1.0, "med": 0.7, "light": 0.3}.get(drink.intensity, 0.0)

    if "wants_cozy" in signals:
        score += 0.6 if drink.served == "hot" else 0.1
        score += 0.2 if "cozy" in drink.tags or "comfort" in drink.tags else 0.0

    if "wants_refreshing" in signals:
        score += 0.6 if drink.served in ("iced", "blended") else 0.0
        score += 0.2 if "refreshing" in drink.tags else 0.0

    if "stressed" in signals:
        score += 0.2 if "calming" in drink.tags or drink.category == "tea" else 0.0
        score += 0.2 if drink.sweetness in ("med", "high") else 0.0

    if "treat_yourself" in signals:
        score += 0.4 if drink.sweetness == "high" else 0.1
        score += 0.3 if drink.category == "frappuccino" else 0.0

    return score


def _preference_penalty(drink: Drink, prefs: RecommendPreferences | None, signals: set[str]) -> float:
    avoid_caffeine = (prefs.avoid_caffeine if prefs else False) or ("avoid_caffeine" in signals)
    prefer_iced = (prefs.prefer_iced if prefs else False) or ("prefer_iced" in signals)

    penalty = 0.0
    if avoid_caffeine and drink.caffeine != "none":
        penalty += 2.0
    if prefer_iced and drink.served == "hot":
        penalty += 0.6
    return penalty


def _weather_fit(drink: Drink, weather: WeatherContext) -> float:
    base = _served_score(drink.served, weather)
    if weather.is_rainy or weather.is_snowy:
        base += 0.2 if "cozy" in drink.tags or "comfort" in drink.tags else 0.0
    if weather.is_hot:
        base += 0.2 if "refreshing" in drink.tags else 0.0
    return base


def _reason(drink: Drink, weather: WeatherContext, signals: set[str]) -> str:
    parts: list[str] = []

    weather_phrase = f"{round(weather.temp_f)}°F and {weather.condition_text}".strip()
    if weather.is_cold or weather.is_rainy or weather.is_snowy:
        parts.append(f"It’s {weather_phrase}, so a {drink.served} drink fits the vibe.")
    elif weather.is_hot:
        parts.append(f"It’s {weather_phrase}, so something {drink.served} is more refreshing.")
    else:
        parts.append(f"Given it’s {weather_phrase}, this is a solid all-around pick.")

    if "needs_focus" in signals:
        parts.append("Your note about studying/focus pairs well with some caffeine and a more intense profile.")
    elif "needs_energy" in signals:
        parts.append("For feeling sluggish, a bit more caffeine can help you ramp up.")
    elif "stressed" in signals:
        parts.append("Since you’re stressed, a smoother, comforting option can be easier to sip.")

    if drink.flavor_notes:
        parts.append(f"Flavor: {', '.join(drink.flavor_notes[:3])}.")

    return " ".join(parts)


def recommend_drinks(
    *,
    mood_text: str,
    weather: WeatherContext,
    menu: list[Drink],
    preferences: RecommendPreferences | None,
    k: int = 3,
) -> list[RecommendationItem]:
    signals = _signals_from_mood(mood_text)

    scored: list[tuple[float, Drink]] = []
    for drink in menu:
        score = 0.0
        score += 1.2 * _weather_fit(drink, weather)
        score += 1.4 * _mood_fit(drink, signals)
        score -= _preference_penalty(drink, preferences, signals)
        scored.append((score, drink))

    scored.sort(key=lambda x: x[0], reverse=True)

    top: list[RecommendationItem] = []
    for score, drink in scored:
        if len(top) >= k:
            break
        top.append(
            RecommendationItem(
                drink=drink,
                score=round(float(score), 3),
                reason=_reason(drink, weather, signals),
            )
        )

    return top
