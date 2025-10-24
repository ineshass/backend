from flask import Flask, request, jsonify

app = Flask(__name__)

# 🌿 Fonction du coefficient cultural (Kc)
def calculate_crop_coefficient(ndvi_score: float, growth_stage: str = 'mid') -> float:
    base_kc = {'initial': 0.50, 'mid': 0.65, 'late': 0.60}

    if ndvi_score < 0.3:
        adjustment = 0.15
    elif ndvi_score < 0.5:
        adjustment = 0.10
    elif ndvi_score < 0.7:
        adjustment = 0.05
    else:
        adjustment = 0.0

    kc = base_kc.get(growth_stage, 0.65) + adjustment
    kc = min(max(kc, 0.4), 0.85)  # ✅ Limite pour éviter valeurs irréalistes
    return kc

# 🌐 API Flask : calcul du Kc
@app.route('/calculate_kc', methods=['GET'])
def calculate_kc_api():
    try:
        # 📥 Récupération des paramètres depuis l'URL
        ndvi_score = float(request.args.get('ndvi'))
        growth_stage = request.args.get('growth_stage', 'mid')

        # 📊 Calcul du Kc
        kc_value = calculate_crop_coefficient(ndvi_score, growth_stage)

        return jsonify({
            'success': True,
            'ndvi': ndvi_score,
            'growth_stage': growth_stage,
            'kc': round(kc_value, 3)
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

# 🚀 Lancer serveur Flask
if __name__ == '__main__':
    app.run(debug=True, port=5008)
