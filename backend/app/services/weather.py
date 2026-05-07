from __future__ import annotations

from dataclasses import dataclass
import zlib

import httpx

from app.models.types import WeatherContext


@dataclass(frozen=True)
class _GeoHit:
    name: str
    lat: float
    lon: float
    country: str | None = None
    state: str | None = None

    def display_name(self) -> str:
        parts = [self.name]
        if self.state:
            parts.append(self.state)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts)


class WeatherClient:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0))

    async def __aenter__(self) -> "WeatherClient":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: object | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    async def geocode(self, query: str) -> _GeoHit:
        q = query.strip()
        if not q:
            raise ValueError("Location query is required.")

        url = "https://api.openweathermap.org/geo/1.0/direct"
        params = {"q": q, "limit": 1, "appid": self._api_key}
        resp = await self._client.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()
        if not payload:
            raise ValueError("Could not resolve location. Try a more specific city/ZIP.")

        hit = payload[0]
        return _GeoHit(
            name=hit.get("name") or q,
            lat=float(hit["lat"]),
            lon=float(hit["lon"]),
            country=hit.get("country"),
            state=hit.get("state"),
        )

    async def current_weather(self, lat: float, lon: float) -> WeatherContext:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"lat": lat, "lon": lon, "units": "imperial", "appid": self._api_key}
        resp = await self._client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

        main = data.get("main") or {}
        weather_list = data.get("weather") or []
        condition = (weather_list[0].get("main") if weather_list else "") or ""
        condition_desc = (weather_list[0].get("description") if weather_list else "") or ""
        condition_text = condition_desc or condition

        temp_f = float(main.get("temp"))
        feels_like_f = float(main.get("feels_like"))

        is_cold = temp_f <= 55
        is_hot = temp_f >= 80
        cond_lower = f"{condition} {condition_text}".lower()
        is_rainy = any(k in cond_lower for k in ["rain", "drizzle", "thunderstorm"])
        is_snowy = "snow" in cond_lower
        is_clear = any(k in cond_lower for k in ["clear", "sun"])

        return WeatherContext(
            location_name=str(data.get("name") or ""),
            temp_f=temp_f,
            feels_like_f=feels_like_f,
            condition_text=condition_text,
            is_cold=is_cold,
            is_hot=is_hot,
            is_rainy=is_rainy,
            is_snowy=is_snowy,
            is_clear=is_clear,
        )

    async def get_weather_for_query(self, query: str) -> WeatherContext:
        hit = await self.geocode(query)
        weather = await self.current_weather(hit.lat, hit.lon)
        return weather.model_copy(update={"location_name": hit.display_name()})


def dummy_weather_for_query(query: str) -> WeatherContext:
    q = query.strip()
    if not q:
        raise ValueError("Location query is required.")

    # Stable pseudo-randomness based on the query.
    seed = zlib.adler32(q.lower().encode("utf-8"))
    temp_f = 40 + (seed % 55)  # 40..94
    feels_like_f = temp_f + ((seed >> 3) % 7) - 3

    conditions = [
        ("clear sky", True, False, False, False),
        ("overcast clouds", False, False, False, False),
        ("light rain", False, True, False, False),
        ("snow", False, False, True, False),
    ]
    condition_text, clear, rainy, snowy, _ = conditions[seed % len(conditions)]

    is_cold = temp_f <= 55
    is_hot = temp_f >= 80
    is_rainy = rainy
    is_snowy = snowy
    is_clear = clear

    # Make weather internally consistent.
    if is_cold and is_hot:
        is_hot = False
    if is_snowy:
        is_rainy = False

    return WeatherContext(
        location_name=q,
        temp_f=float(temp_f),
        feels_like_f=float(feels_like_f),
        condition_text=condition_text,
        is_cold=is_cold,
        is_hot=is_hot,
        is_rainy=is_rainy,
        is_snowy=is_snowy,
        is_clear=is_clear,
    )
