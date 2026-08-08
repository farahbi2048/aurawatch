from app.services.status import health_category, summarize_readings


def test_health_categories_follow_tasmanian_thresholds():
    assert health_category(3) == "Good"
    assert health_category(12.5) == "Fair"
    assert health_category(25) == "Poor"
    assert health_category(50) == "Very Poor"
    assert health_category(150) == "Extremely Poor"


def test_three_consecutive_elevated_readings_activate_alert():
    readings = [
        {"pm25": float(value), "observed_at": str(index), "is_demo": 1}
        for index, value in enumerate([4] * 20 + [31, 42, 58])
    ]
    summary = summarize_readings(readings)
    assert summary["alert_active"] is True
    assert summary["is_anomalous"] is True


def test_rolling_hour_requires_six_ten_minute_samples():
    readings = [
        {"pm25": 8.0, "observed_at": str(index), "is_demo": 0}
        for index in range(5)
    ]
    summary = summarize_readings(readings)
    assert summary["rolling_hour_pm25"] is None
    assert summary["health_category"] == "Insufficient data"
