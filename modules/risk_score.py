"""
AI Risk Scoring Module
Calculates a 0-100 risk score based on multi-factor weighted analysis.
"""

def calculate_risk_score(severity, weather, degradation_score, num_vehicles, safety_index):
    """
    Assign weighted scoring:
    Severity Weight = 40%
    Weather Impact = 15%
    Road Degradation = 20%
    Traffic Density = 15%
    Regional Safety Index = 10%
    """
    
    # 1. Severity Weight (40%)
    severity_map = {'Fatal': 100, 'Serious': 60, 'Minor': 30}
    severity_val = severity_map.get(severity, 30)
    w_severity = severity_val * 0.40
    
    # 2. Weather Impact (15%)
    weather_map = {'Stormy': 100, 'Rainy': 80, 'Foggy': 60, 'Clear': 20}
    weather_val = weather_map.get(weather, 20)
    w_weather = weather_val * 0.15
    
    # 3. Road Degradation (20%)
    # degradation_score is already 0-100
    w_degradation = degradation_score * 0.20
    
    # 4. Traffic Density (15%)
    # num_vehicles scaled to 0-100 (assuming 10+ vehicles is max density)
    traffic_val = min(int(num_vehicles) * 10, 100)
    w_traffic = traffic_val * 0.15
    
    # 5. Regional Safety Index (10%)
    # safety_index is signal_base 0-2 (0=Safe, 1=Serious, 2=Fatal) -> scale to 0-100
    safety_val = min(safety_index * 50, 100)
    w_safety = safety_val * 0.10
    
    # Total Score
    total_score = w_severity + w_weather + w_degradation + w_traffic + w_safety
    
    # Ensure range 0-100
    final_score = int(min(max(total_score, 0), 100))
    
    # Classification
    if final_score >= 70:
        level = "High Risk Zone"
        color = "#ef4444" # Red
    elif final_score >= 40:
        level = "Medium Risk Zone"
        color = "#f59e0b" # Orange
    else:
        level = "Low Risk Zone"
        color = "#10b981" # Green
        
    return final_score, level, color
