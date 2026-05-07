from app.models.types import WeatherContext
from app.services.recommender import recommend_drinks
from app.data.menu_loader import load_menu


def test_recommender_prefers_hot_when_cold() -> None:
    menu = load_menu()
    weather = WeatherContext(
        location_name="Testville",
        temp_f=45,
        feels_like_f=40,
        condition_text="rain",
        is_cold=True,
        is_hot=False,
        is_rainy=True,
        is_snowy=False,
        is_clear=False,
    )

    recs = recommend_drinks(mood_text="I am feeling sluggish and need to study", weather=weather, menu=menu, preferences=None)
    assert recs
    assert recs[0].drink.served in ("hot",)


def test_recommender_prefers_iced_when_hot() -> None:
    menu = load_menu()
    weather = WeatherContext(
        location_name="Testville",
        temp_f=92,
        feels_like_f=95,
        condition_text="clear sky",
        is_cold=False,
        is_hot=True,
        is_rainy=False,
        is_snowy=False,
        is_clear=True,
    )

    recs = recommend_drinks(mood_text="It is super hot and I want something refreshing", weather=weather, menu=menu, preferences=None)
    assert recs
    assert recs[0].drink.served in ("iced", "blended")
