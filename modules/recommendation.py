"""
AI Safety Recommendation Module
Generates context-aware safety suggestions based on predictive output.
"""

def generate_recommendations(severity, weather, road_condition, risk_score, num_vehicles):
    """
    Generate intelligent safety suggestions based on model output.
    """
    recommendations = []
    
    # 1. Road Maintenance & Condition
    if severity == 'Fatal' or road_condition in ['Damaged', 'Wet']:
        recommendations.append("Immediate road maintenance assessment required")
        recommendations.append("Deploy mobile repair teams for surface inspection")
    
    # 2. Traffic Control & Logic
    if int(num_vehicles) > 5 or risk_score > 60:
        recommendations.append("Enhance traffic control measures in this zone")
        recommendations.append("Install automated speed-limiting warning signs")
        
    # 3. Weather Safety
    if weather in ['Rainy', 'Stormy', 'Foggy']:
        recommendations.append("Increase visibility with high-intensity hazard lighting")
        recommendations.append("Display 'Reduce Speed - Adverse Weather' warnings on VMS")
        
    # 4. Critical Risk (High Risk Zone)
    if risk_score >= 70:
        recommendations.append("Deploy emergency response standby for rapid intervention")
        recommendations.append("Implement peak-hour traffic diversion protocols")
        
    # 5. Default Safety
    if not recommendations:
        recommendations.append("Routine safety monitoring and patrol")
        recommendations.append("Regular infrastructure health check")
        
    return recommendations
