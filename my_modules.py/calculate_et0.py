from flask import Flask, request, jsonify
import math
import datetime

app = Flask(__name__)

# 🌤️ Fonction ET0 donnée
def calculate_et0(temp_max: float, temp_min: float, humidity: float, wind_speed: float, latitude: float, day_of_year: int) -> float:
    temp_mean = (temp_max + temp_min) / 2.0
    lat_rad = math.radians(latitude)
    solar_declination = 0.409 * math.sin((2 * math.pi / 365) * day_of_year - 1.39)
    sunset_angle = math.acos(max(-1.0, min(1.0, -math.tan(lat_rad) * math.tan(solar_declination))))
    dr = 1 + 0.033 * math.cos(2 * math.pi * day_of_year / 365)
    ra = 37.6 * dr * (sunset_angle * math.sin(lat_rad) * math.sin(solar_declination) +
                      math.cos(lat_rad) * math.cos(solar_declination) * math.sin(sunset_angle))
    rs = (0.25 + 0.5) * ra
    rn = max(0.0, 0.77 * rs - 0.9)
    e_tmax = 0.6108 * math.exp((17.27 * temp_max) / (temp_max + 237.3))
    e_tmin = 0.6108 * math.exp((17.27 * temp_min) / (temp_min + 237.3))
    es = (e_tmax + e_tmin) / 2.0
    ea = es * (humidity / 100.0)
    vpd = max(0.0, es - ea)
    denom = math.log(67.8 * 10 + 5.42)
    u2 = wind_speed * (4.87 / denom) if denom > 0 else wind_speed
    try:
        et0 = (0.408 * rn + (900.0 / (temp_mean + 273.0)) * u2 * vpd) / (1.0 + 0.34 * u2)
    except Exception:
        et0 = 0.0
    return max(0.0, et0)

# 🌐 API Flask pour calculer ET0
@app.route("/calculate_et0", methods=["GET"])
def calculate_et0_api():
    try:
        temp_max = float(request.args.get("temp_max"))
        temp_min = float(request.args.get("temp_min"))
        humidity = float(request.args.get("humidity"))
        wind_speed = float(request.args.get("wind_speed"))
        latitude = float(request.args.get("latitude"))

        day_of_year = int(request.args.get("day_of_year", datetime.date.today().timetuple().tm_yday))

        et0_result = calculate_et0(temp_max, temp_min, humidity, wind_speed, latitude, day_of_year)

        return jsonify({
            "success": True,
            "et0_mm_day": round(et0_result, 3),
            "inputs": {
                "temp_max": temp_max,
                "temp_min": temp_min,
                "humidity": humidity,
                "wind_speed": wind_speed,
                "latitude": latitude,
                "day_of_year": day_of_year
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

# 🚀 Lancer le serveur Flask
if __name__ == "__main__":
    app.run(debug=True, port=5007)
