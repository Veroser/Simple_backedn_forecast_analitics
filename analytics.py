def calculate_general_stats(records: list) -> dict:
    if not records:
        return {"message": "Нет данных для анализа"}

    temperatures = [record["temperature"] for record in records]
    hottest = max(records, key=lambda record: record["temperature"])
    coldest = min(records, key=lambda record: record["temperature"])
    windiest = max(records, key=lambda record: record["wind_speed"])

    return {
        "total_records": len(records),
        "avg_temperature": round(sum(temperatures) / len(temperatures), 1),
        "hottest": {
            "city": hottest["city"],
            "temperature": hottest["temperature"]
        },
        "coldest": {
            "city": coldest["city"],
            "temperature": coldest["temperature"]
        },
        "windiest": {
            "city": windiest["city"],
            "wind_speed": windiest["wind_speed"]
        }
    }


def get_city_summary(records: list, city: str) -> dict:
    city_records = [
        record for record in records
        if record["city"].lower() == city.lower()
    ]

    if not city_records:
        return {"message": f"Нет данных по городу {city}"}

    temperatures = [record["temperature"] for record in city_records]
    avg_temperature = round(sum(temperatures) / len(temperatures), 1)

    if avg_temperature < 0:
        advice = "Одевайтесь тепло, на улице мороз!"
    elif avg_temperature <= 15:
        advice = "Прохладно, лучше взять куртку."
    else:
        advice = "Тепло, можно идти налегке."

    return {
        "city": city_records[0]["city"],
        "checks_count": len(city_records),
        "avg_temperature": avg_temperature,
        "min_temperature": min(temperatures),
        "max_temperature": max(temperatures),
        "advice": advice
    }
