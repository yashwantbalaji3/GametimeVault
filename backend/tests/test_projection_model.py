from app.services.release_calendar import ProjectionInput, project, _rookie_multiplier


def test_rookie_multiplier_monotonic():
    assert _rookie_multiplier(0.2) < _rookie_multiplier(0.5) < _rookie_multiplier(0.9)


def test_projection_day1_above_msrp_for_strong_rookie_class():
    p = project(ProjectionInput(
        brand="Bowman", product="Chrome", configuration="fotl_box",
        msrp_cents=19999, rookie_class_score=0.9,
    ))
    day1, low, high, conf = p["day1"]
    assert day1 > 19999
    assert low <= day1 <= high
    assert conf > 0


def test_projection_decays_over_horizons():
    p = project(ProjectionInput(
        brand="Topps", product="Chrome", configuration="hobby_box",
        msrp_cents=13000, rookie_class_score=0.6,
    ))
    assert p["day1"][0] > p["m1"][0] > p["m6"][0]
