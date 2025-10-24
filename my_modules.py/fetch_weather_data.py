from flask import Flask, request, jsonify
from typing import Dict, Any
import requests

# =====================================================
# 🔐 TES VARIABLES GLOBALES (à adapter)
# =====================================================
OPENWEATHER_API_KEY = "TA_CLÉ_API_ICI"  # ⛔ Remplace par ta vraie clé API OpenWeather
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"
REQUESTS_TIMEOUT = 5  # secondes

app = Flask(__name__)

# =====================================================
# ✅ 1️⃣ FONCTION : RÉCUPÉRATION MÉTÉO
# =====================================================
def fetch_weather_data(lat: float, lon: float) -> Dict[str, Any]:
    try:
        # Données météo actuelles
        current_url = f"{OPENWEATHER_BASE_URL}/weather"
        current_params = {
            'lat': lat,
            'lon': lon,
            'appid': OPENWEATHER_API_KEY,
            'units': 'metric'
        }
        current_resp = requests.get(current_url, params=current_params, timeout=REQUESTS_TIMEOUT)
        current_resp.raise_for_status()
        current_data = current_resp.json()

        # Prévisions sur 5 jours (toutes les 3h)
        forecast_url = f"{OPENWEATHER_BASE_URL}/forecast"
        forecast_params = {
            'lat': lat,
            'lon': lon,
            'appid': OPENWEATHER_API_KEY,
            'units': 'metric',
            'cnt': 40
        }
        forecast_resp = requests.get(forecast_url, params=forecast_params, timeout=REQUESTS_TIMEOUT)
        forecast_resp.raise_for_status()
        forecast_data = forecast_resp.json()

        # Regrouper chaque 24h ≈ toutes les 8 valeurs dans la liste
        daily_forecast = []
        items = forecast_data.get('list', [])
        for i in range(0, len(items), 8):
            item = items[i]
            daily_forecast.append({
                'date': item['dt_txt'].split()[0],
                'temp_max': item['main'].get('temp_max', item['main'].get('temp')),
                'temp_min': item['main'].get('temp_min', item['main'].get('temp')),
                'humidity': item['main'].get('humidity'),
                'wind_speed': item.get('wind', {}).get('speed', 0.0),
                'weather': item.get('weather', [{}])[0].get('main', ''),
                'rain_probability': item.get('pop', 0) * 100
            })

        return {
            'success': True,
            'current': {
                'temperature': current_data['main'].get('temp'),
                'humidity': current_data['main'].get('humidity'),
                'wind_speed': current_data.get('wind', {}).get('speed', 0.0),
                'weather': current_data.get('weather', [{}])[0].get('main', ''),
                'description': current_data.get('weather', [{}])[0].get('description', '')
            },
            'forecast': daily_forecast[:7]
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'current': {
                'temperature': 28,
                'humidity': 65,
                'wind_speed': 3.5,
                'weather': 'Clear',
                'description': 'clear sky'
            },
            'forecast': [
                {'date': '2025-10-25', 'temp_max': 30, 'temp_min': 20, 'humidity': 60, 'wind_speed': 3.2, 'weather': 'Clear', 'rain_probability': 5},
                {'date': '2025-10-26', 'temp_max': 29, 'temp_min': 19, 'humidity': 65, 'wind_speed': 3.5, 'weather': 'Clear', 'rain_probability': 10},
                {'date': '2025-10-27', 'temp_max': 27, 'temp_min': 18, 'humidity': 70, 'wind_speed': 4.0, 'weather': 'Clouds', 'rain_probability': 30}
            ]
        }

# =====================================================
# 🌐 2️⃣ ROUTE API Flask
# =====================================================
@app.route("/weather", methods=["GET"])
def weather_api():
    try:
        lat = float(request.args.get("lat"))
        lon = float(request.args.get("lon"))

        data = fetch_weather_data(lat, lon)
        return jsonify(data)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

# =====================================================
# 🚀 3️⃣ LANCEMENT SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=True, port=5006)
