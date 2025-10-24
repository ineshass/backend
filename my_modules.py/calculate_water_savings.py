from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Dict

app = Flask(__name__)
CORS(app)  # permet les requêtes depuis un frontend

# 🌊 Fonction calculate_water_savings
def calculate_water_savings(traditional_amount: float, smart_amount: float) -> Dict[str, float]:
    """
    Calculate water and cost savings.
    Inputs are in cubic meters (m3). Cost baseline: 0.5 TND per m3 (approx).
    """
    if traditional_amount <= 0 or smart_amount < 0:
        return {
            'water_saved_liters': 0.0,
            'water_saved_cubic_meters': 0.0,
            'percentage_saved': 0.0,
            'cost_saved_tnd': 0.0,
            'cost_saved_usd': 0.0
        }

    water_saved_m3 = max(0.0, traditional_amount - smart_amount)
    water_saved_liters = water_saved_m3 * 1000.0
    percentage_saved = (water_saved_m3 / traditional_amount) * 100.0 if traditional_amount > 0 else 0.0

    # Cost savings (approx 0.5 TND per m3)
    cost_saved_tnd = water_saved_m3 * 0.5
    cost_saved_usd = cost_saved_tnd * 0.32  # conversion approximative

    return {
        'water_saved_liters': round(water_saved_liters, 2),
        'water_saved_cubic_meters': round(water_saved_m3, 2),
        'percentage_saved': round(percentage_saved, 2),
        'cost_saved_tnd': round(cost_saved_tnd, 2),
        'cost_saved_usd': round(cost_saved_usd, 2)
    }

# 🌐 Route test serveur
@app.route("/")
def home():
    return "✅ Water Savings Flask server is running!"

# 🌐 Route API pour calculer économies d'eau
@app.route("/water_savings", methods=["GET"])
def water_savings_api():
    try:
        traditional_amount = float(request.args.get("traditional_amount"))
        smart_amount = float(request.args.get("smart_amount"))

        result = calculate_water_savings(traditional_amount, smart_amount)
        return jsonify({"success": True, "result": result})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

# 🚀 Lancer le serveur Flask
if __name__ == "__main__":
    app.run(debug=True, port=5012)
