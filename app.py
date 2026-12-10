import os
from copy import deepcopy

from flask import Flask, jsonify, render_template, request

MATERIAL_DATA = [
    {
        "id": "MAT-014",
        "name": "Base resin feed",
        "category": "Raw material",
        "supplier": "North Coast Materials",
        "on_hand": 820,
        "daily_demand": 94,
        "inbound_qty": 1200,
        "arrival_days": 7,
        "needed_in_days": 9,
        "unit": "t",
        "order": "PO-73041",
    },
    {
        "id": "MAT-027",
        "name": "Process solvent",
        "category": "Solvent",
        "supplier": "Harbor Chemical Supply",
        "on_hand": 310,
        "daily_demand": 58,
        "inbound_qty": 700,
        "arrival_days": 8,
        "needed_in_days": 6,
        "unit": "t",
        "order": "PO-73058",
    },
    {
        "id": "MAT-033",
        "name": "Catalyst blend",
        "category": "Catalyst",
        "supplier": "Specialty Inputs Ltd.",
        "on_hand": 82,
        "daily_demand": 9,
        "inbound_qty": 150,
        "arrival_days": 5,
        "needed_in_days": 11,
        "unit": "t",
        "order": "PO-73066",
    },
    {
        "id": "MAT-041",
        "name": "Stabilizer package",
        "category": "Additive",
        "supplier": "Central Additives",
        "on_hand": 540,
        "daily_demand": 31,
        "inbound_qty": 400,
        "arrival_days": 4,
        "needed_in_days": 12,
        "unit": "t",
        "order": "PO-73072",
    },
    {
        "id": "MAT-052",
        "name": "Packaging drums",
        "category": "Packaging",
        "supplier": "Regional Packaging",
        "on_hand": 14600,
        "daily_demand": 1080,
        "inbound_qty": 12000,
        "arrival_days": 6,
        "needed_in_days": 8,
        "unit": "units",
        "order": "PO-73090",
    },
]


def _scenario(delay_days):
    materials = deepcopy(MATERIAL_DATA)
    for material in materials:
        coverage_days = material["on_hand"] / material["daily_demand"]
        expected_arrival = material["arrival_days"] + delay_days
        gap_days = max(0.0, expected_arrival - coverage_days)
        arrival_gap_units = round(gap_days * material["daily_demand"], 1)
        material["coverage_days"] = round(coverage_days, 1)
        material["scenario_arrival_days"] = expected_arrival
        material["gap_days"] = round(gap_days, 1)
        material["arrival_gap_units"] = arrival_gap_units
        material["status"] = "At risk" if gap_days >= 2 else "Watch" if gap_days > 0 else "Covered"
    return materials


def _delay_days():
    value = request.args.get("delay_days", default="0")
    try:
        delay = int(value)
    except (TypeError, ValueError):
        return None
    return delay if 0 <= delay <= 30 else None


def create_app():
    app = Flask(__name__, template_folder="app/templates", static_folder="app/static")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "data": "fictional demonstration"})

    @app.get("/api/overview")
    def overview():
        delay = _delay_days()
        if delay is None:
            return jsonify({"error": "delay_days must be a whole number from 0 to 30."}), 400
        materials = _scenario(delay)
        return jsonify({
            "material_count": len(materials),
            "at_risk_count": sum(item["status"] == "At risk" for item in materials),
            "watch_count": sum(item["status"] == "Watch" for item in materials),
            "covered_count": sum(item["status"] == "Covered" for item in materials),
            "delay_days": delay,
            "boundary": "Scenario flags are planning prompts based on fictional demand and lead times.",
        })

    @app.get("/api/materials")
    def list_materials():
        delay = _delay_days()
        if delay is None:
            return jsonify({"error": "delay_days must be a whole number from 0 to 30."}), 400
        status = request.args.get("status", "").strip()
        search = request.args.get("q", "").strip().casefold()
        if status not in {"", "At risk", "Watch", "Covered"}:
            return jsonify({"error": "Unsupported status filter."}), 400
        materials = _scenario(delay)
        if status:
            materials = [item for item in materials if item["status"] == status]
        if search:
            materials = [
                item for item in materials
                if search in item["id"].casefold()
                or search in item["name"].casefold()
                or search in item["supplier"].casefold()
            ]
        return jsonify({"items": materials, "delay_days": delay})

    @app.get("/api/materials/<material_id>")
    def material_detail(material_id):
        delay = _delay_days()
        if delay is None:
            return jsonify({"error": "delay_days must be a whole number from 0 to 30."}), 400
        material = next((item for item in _scenario(delay) if item["id"] == material_id), None)
        if material is None:
            return jsonify({"error": "Material not found."}), 404
        return jsonify(material)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5006")), debug=False)
