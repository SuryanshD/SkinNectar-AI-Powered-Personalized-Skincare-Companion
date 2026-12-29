"""Flask app: a skincare routine finder over Sephora product data."""

import os

from flask import Flask, jsonify, render_template, request

from skinnectar.recommender import CONCERN_INGREDIENTS, SKIN_TYPES, load_products, recommend

app = Flask(__name__)

# Loaded once at start-up. The path is relative to this file, so the app runs
# from any working directory.
products = load_products()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend_route():
    skin_type = request.form.get("skin_type", "")
    concerns = [
        request.form.get("skin_concern1", "").strip().lower(),
        request.form.get("skin_concern2", "").strip().lower(),
    ]
    concerns = [c for c in concerns if c]

    try:
        max_price = float(request.form.get("price_range", ""))
    except ValueError:
        return jsonify(error="Enter a budget in dollars."), 400

    if skin_type not in SKIN_TYPES:
        return jsonify(error=f"Choose a skin type: {', '.join(SKIN_TYPES)}."), 400
    if max_price < 0:
        return jsonify(error="The budget can't be negative."), 400
    unknown = [c for c in concerns if c not in CONCERN_INGREDIENTS]
    if not concerns or unknown:
        return jsonify(error="Choose at least one skin concern from the list."), 400

    return jsonify(recommend(products, skin_type, max_price, concerns))


if __name__ == "__main__":
    # Debug mode only when asked for; it must never be on in a deployment.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
