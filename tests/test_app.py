import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_overview_changes_when_delay_scenario_changes(client):
    assert client.get("/").status_code == 200
    baseline = client.get("/api/overview?delay_days=0").json
    delayed = client.get("/api/overview?delay_days=5").json
    assert baseline["material_count"] == 5
    assert delayed["delay_days"] == 5
    assert delayed["at_risk_count"] >= baseline["at_risk_count"]
    assert "fictional demand" in delayed["boundary"]


def test_material_list_supports_search_and_risk_filter(client):
    response = client.get("/api/materials?status=At%20risk&q=solvent")
    assert response.status_code == 200
    assert response.json["items"]
    assert all(item["status"] == "At risk" for item in response.json["items"])
    assert all("solvent" in item["name"].casefold() for item in response.json["items"])


def test_material_detail_exposes_inputs_and_calculated_gap(client):
    response = client.get("/api/materials/MAT-027?delay_days=3")
    assert response.status_code == 200
    material = response.json
    assert material["scenario_arrival_days"] == 11
    assert material["coverage_days"] == 5.3
    assert material["arrival_gap_units"] > 0


@pytest.mark.parametrize("value", ["-1", "31", "2.5", "later"])
def test_invalid_delay_scenarios_are_rejected(client, value):
    assert client.get(f"/api/overview?delay_days={value}").status_code == 400


def test_unknown_material_returns_404(client):
    assert client.get("/api/materials/UNKNOWN").status_code == 404
