from fastapi import APIRouter, HTTPException

from app.core.settings import get_settings
from app.data.menu_loader import load_menu
from app.models.recommend import RecommendRequest, RecommendResponse
from app.services.recommender import recommend_drinks
from app.services.weather import WeatherClient, dummy_weather_for_query

router = APIRouter()


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(payload: RecommendRequest) -> RecommendResponse:
    settings = get_settings()
    menu = load_menu()

    try:
        if settings.use_dummy_weather or not settings.openweather_api_key:
            weather = dummy_weather_for_query(payload.location_query)
        else:
            async with WeatherClient(api_key=settings.openweather_api_key) as weather_client:
                weather = await weather_client.get_weather_for_query(payload.location_query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Weather service request failed.") from exc

    recs = recommend_drinks(
        mood_text=payload.mood_text,
        weather=weather,
        menu=menu,
        preferences=payload.preferences,
    )

    return RecommendResponse(weather=weather, recommendations=recs)
