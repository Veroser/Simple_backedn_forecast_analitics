from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from analytics import calculate_general_stats, get_city_summary
from database import (
    init_db,
    save_weather_to_db,
    get_weather_history,
    delete_city_history,
)
from weather_api import fetch_weather_from_api


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print("База данных готова к работе!")
    yield


app = FastAPI(title="Асинхронный Метеосервис", lifespan=lifespan)


@app.post("/weather/{city}")
async def check_and_save_weather(city: str):
    weather = await fetch_weather_from_api(city)

    if not weather:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Не удалось получить погоду для города '{city}'. "
                "Проверьте название или API-ключ."
            )
        )

    await save_weather_to_db(
        weather["city"],
        weather["temperature"],
        weather["description"],
        weather["wind_speed"]
    )
    return {
        "message": "Погода получена и сохранена в базу",
        "data": weather
    }


@app.get("/history")
async def read_history():
    records = await get_weather_history()
    return {"total": len(records), "history": records}


@app.delete("/history/{city}")
async def clear_city_history(city: str):
    deleted_count = await delete_city_history(city)

    if deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail=f"Записей для города '{city}' в базе не найдено."
        )

    return {
        "message": f"Удалено записей для города '{city}': {deleted_count}"
    }


@app.get("/analytics")
async def get_analytics():
    records = await get_weather_history()
    return calculate_general_stats(records)


@app.get("/analytics/{city}")
async def get_city_analytics(city: str):
    records = await get_weather_history()
    return get_city_summary(records, city)


@app.post("/webhook/weather")
async def weather_webhook(payload: dict):
    required_fields: list = [
        "city",
        "temperature",
        "description",
        "wind_speed"
    ]

    for field in required_fields:
        if field not in payload:
            raise HTTPException(
                status_code=400,
                detail="в данных нет нужных полей"
            )

    await save_weather_to_db(
        payload["city"],
        payload["temperature"],
        payload["description"],
        payload["wind_speed"],
    )

    return {
        "status": 200,
        "city": payload["city"]
    }
