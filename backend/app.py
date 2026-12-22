"""JSON API for the recommender. Also serves the built frontend when present."""

import json
import os
from dataclasses import asdict
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from backend.recommender import DATA_DIR, Recommender

DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
CITIES = ("chicago", "washingtondc")


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    recommender = Recommender.from_files()

    @app.get("/api/options")
    def options():
        return jsonify(
            neighborhoods=sorted(recommender.source.index),
            activities=recommender.activities,
        )

    @app.get("/api/boundaries/<city>")
    def boundaries(city: str):
        if city not in CITIES:
            return jsonify(error=f"Unknown city: {city}"), 404
        return jsonify(json.loads((DATA_DIR / f"{city}.geojson").read_text()))

    @app.post("/api/recommend")
    def recommend():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("neighborhood"), str):
            return jsonify(error="'neighborhood' is required"), 400
        activities = body.get("activities", [])
        if not isinstance(activities, list) or not all(isinstance(a, str) for a in activities):
            return jsonify(error="'activities' must be a list of strings"), 400
        try:
            scores = recommender.score_all(body["neighborhood"], activities)
            matches = recommender.recommend(body["neighborhood"], activities)
        except ValueError as error:
            return jsonify(error=str(error)), 400
        return jsonify(
            matches=[asdict(m) for m in matches],
            scores={name: round(float(s), 4) for name, s in scores.items()},
        )

    @app.get("/", defaults={"path": "index.html"})
    @app.get("/<path:path>")
    def frontend(path: str):
        return send_from_directory(DIST_DIR, path)

    return app


if __name__ == "__main__":
    create_app().run(port=int(os.environ.get("PORT", "5000")))
