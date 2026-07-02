"""
Smart Road Safety and Degradation Analysis System
Flask Application - Main Entry Point
"""
import os
import sys
from flask import Flask, render_template, jsonify, request  # type: ignore

# Fix import paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from modules.risk_mapping import get_risk_zones  # type: ignore
from modules.predict_severity import predict_severity, get_model_info  # type: ignore
from modules.degradation import get_degradation_analysis, get_dashboard_stats  # type: ignore
from modules.predict_road_condition import predict_road_condition  # type: ignore

app = Flask(__name__)
app.config['SECRET_KEY'] = 'road-safety-2026'


# ─── PAGE ROUTES ────────────────────────────────────────────

@app.route('/')
def home():
    """Home / landing page."""
    return render_template('home.html')


@app.route('/dashboard')
def dashboard():
    """Main analytics dashboard home page (Grid of cards)."""
    stats = get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)

@app.route('/module/map')
def view_map():
    return render_template('map.html')

@app.route('/module/predict-severity')
def view_predict_severity():
    return render_template('predict_severity.html')

@app.route('/module/dss')
def view_dss():
    return render_template('dss.html')

@app.route('/module/predict-road')
def view_predict_road():
    return render_template('predict_road.html')

@app.route('/module/performance')
def view_performance():
    model_info = get_model_info()
    return render_template('performance.html', model_info=model_info)

@app.route('/module/analysis')
def view_analysis():
    return render_template('analysis.html')


# ─── API ENDPOINTS ──────────────────────────────────────────

@app.route('/api/risk-zones')
def api_risk_zones():
    """Get ML-classified risk zones as GeoJSON for map."""
    risk_data = get_risk_zones()
    return jsonify(risk_data)


@app.route('/predict', methods=['POST'])
def api_predict():
    """Predict accident severity from user input."""
    data = request.get_json()
    result = predict_severity(
        weather=data.get('weather', 'Clear'),
        road_condition=data.get('road_condition', 'Dry'),
        lighting=data.get('lighting', 'Daylight'),
        road_type=data.get('road_type', 'Urban Road'),
        speed_limit=data.get('speed_limit', 60),
        num_vehicles=data.get('num_vehicles', 2),
        driver_age=data.get('driver_age', 30),
        alcohol=data.get('alcohol', 'No')
    )
    return jsonify(result)


@app.route('/predict-road', methods=['POST'])
def api_predict_road():
    """Predict road condition based on environment factors."""
    data = request.get_json()
    # Features trained: Weather Conditions, Lighting Conditions, Accident Location Details, Time of Day
    input_data = {
        'Weather Conditions': data.get('weather', 'Clear'),
        'Lighting Conditions': data.get('lighting', 'Daylight'),
        'Accident Location Details': data.get('location', 'Straight Road'),
        'Time of Day': data.get('time', 'Daylight')
    }
    result = predict_road_condition(input_data)
    return jsonify(result)


@app.route('/api/stats')
def api_stats():
    """Get dashboard statistics."""
    stats = get_dashboard_stats()
    return jsonify(stats)


@app.route('/api/degradation')
def api_degradation():
    """Get road degradation analysis data."""
    analysis = get_degradation_analysis()
    return jsonify(analysis)


@app.route('/api/model-metrics')
def api_model_metrics():
    """Get ML model evaluation metrics (Accuracy, Precision, Recall, F1)."""
    info = get_model_info()
    metrics = {
        "accuracy": info.get("accuracy", 0),
        "precision": info.get("precision", 0),
        "recall": info.get("recall", 0),
        "f1_score": info.get("f1_score", 0)
    }
    return jsonify(metrics)


@app.route('/api/model-info')
def api_model_info():
    """Get ML model information."""
    info = get_model_info()
    return jsonify(info)


# ─── RUN APPLICATION ────────────────────────────────────────

if __name__ == '__main__':
    from waitress import serve  # type: ignore
    print("\n" + "=" * 60)
    print("  SMART ROAD SAFETY & DEGRADATION ANALYSIS SYSTEM")
    print("  Dashboard: http://localhost:5000")
    print("=" * 60 + "\n")
    # Use Waitress for a production-ready WSGI server instead of Flask's dev server
    serve(app, host='0.0.0.0', port=5000, _quiet=True)
