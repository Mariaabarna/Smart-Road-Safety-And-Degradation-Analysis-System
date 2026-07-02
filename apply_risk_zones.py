import shutil
import os

def run_patch():
    # 1. Copy dataset
    src = r"C:\Users\acer\Desktop\Road_safety\dataset\RTA Dataset.csv"
    dest = r"C:\Users\acer\Desktop\smart road project\dataset\RTA Dataset.csv"
    try:
        shutil.copy(src, dest)
        print("Copied dataset.")
    except Exception as e:
        print("Copy failed:", e)

    # 2. Write risk_analysis.py
    risk_analysis_code = """
    
import pandas as pd
from sklearn.cluster import KMeans
import numpy as np
import os

# Coordinates for Tamil Nadu center (to map areas across the state)
BASE_LAT = 11.1271
BASE_LNG = 78.6569

def get_risk_zones():
    # Get absolute path relative to the script
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, 'dataset', 'RTA Dataset.csv')
    
    try:
        df = pd.read_csv(file_path)
        
        # Count accidents per area
        if 'Area_accident_occured' in df.columns:
            # Clean up the areas
            df['Area_accident_occured'] = df['Area_accident_occured'].astype(str).str.strip()
            df = df[df['Area_accident_occured'] != 'nan']
            
            area_counts = df['Area_accident_occured'].value_counts().reset_index()
            area_counts.columns = ['Area', 'Count']
            
            # Remove empty or very small counts if necessary, but we'll keep Top 30 for the map to not overcrowd
            area_counts = area_counts.head(40)
            
            # Use KMeans to cluster into 3 risk levels based on counts
            kmeans = KMeans(n_clusters=3, random_state=42)
            area_counts['Cluster'] = kmeans.fit_predict(area_counts[['Count']])
            
            # Map clusters to Risk Levels: High, Medium, Low
            # We sort cluster centers to know which is which (higher count = higher risk)
            cluster_centers = kmeans.cluster_centers_.flatten()
            sorted_clusters = np.argsort(cluster_centers)
            
            risk_map = {
                sorted_clusters[0]: 'Low Risk',
                sorted_clusters[1]: 'Medium Risk',
                sorted_clusters[2]: 'High Risk'
            }
            
            area_counts['Risk_Level'] = area_counts['Cluster'].map(risk_map)
            
            features = []
            # Generate synthetic coordinates around the base lat/lng for visualization
            np.random.seed(42)  # For consistent locations
            for index, row in area_counts.iterrows():
                # Random offset between -2.5 and 2.5 degrees (~250km) for state-wide spread
                lat_offset = np.random.uniform(-2.5, 2.5)
                lng_offset = np.random.uniform(-2.0, 2.0)
                
                features.append({
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [BASE_LNG + lng_offset, BASE_LAT + lat_offset]
                    },
                    'properties': {
                        'area': row['Area'],
                        'count': int(row['Count']),
                        'risk_level': row['Risk_Level'],
                        'type': 'risk_zone'
                    }
                })
            
            return {'type': 'FeatureCollection', 'features': features}
    except Exception as e:
        print("Error processing risk zones:", e)
        return {'type': 'FeatureCollection', 'features': []}
    
    return {'type': 'FeatureCollection', 'features': []}
"""
    try:
        with open(r"C:\Users\acer\Desktop\smart road project\modules\risk_analysis.py", "w", encoding='utf-8') as f:
            f.write(risk_analysis_code)
        print("Wrote risk_analysis.py.")
    except Exception as e:
        print("Write risk_analysis failed:", e)

    # 3. Modify app.py
    app_py_path = r"C:\Users\acer\Desktop\smart road project\app.py"
    try:
        with open(app_py_path, 'r', encoding='utf-8') as f:
            app_content = f.read()
        
        # insert import
        if 'from modules.risk_analysis import get_risk_zones' not in app_content:
            app_content = app_content.replace(
                'from modules.weather import get_weather_data, get_weather_forecast',
                'from modules.weather import get_weather_data, get_weather_forecast\nfrom modules.risk_analysis import get_risk_zones'
            )
        
        # insert route
        if '/api/risk-zones' not in app_content:
            route_str = '''

@app.route('/api/risk-zones')
def api_risk_zones():
    """Get ML-classified risk zones."""
    risk_data = get_risk_zones()
    return jsonify(risk_data)
'''
            app_content = app_content.replace(
                '# ─── RUN APPLICATION ────────────────────────────────────────',
                route_str + '\n# ─── RUN APPLICATION ────────────────────────────────────────'
            )
        
        with open(app_py_path, 'w', encoding='utf-8') as f:
            f.write(app_content)
        print("Modified app.py.")
    except Exception as e:
        print("app.py modification failed:", e)

    # 4. Modify index.html
    index_path = r"C:\Users\acer\Desktop\smart road project\templates\index.html"
    try:
        with open(index_path, 'r', encoding='utf-8') as f:
            html = f.read()

        # Add toggle button
        if 'data-layer="risk"' not in html:
            button_str = '''<button class="layer-btn active" data-layer="risk" onclick="toggleLayer('risk', this)">⚠️ Risk Zones</button>'''
            html = html.replace('Potholes</button>', 'Potholes</button>\n                ' + button_str)

        # Add layer to JS
        if 'risk: L.layerGroup().addTo(map)' not in html:
            html = html.replace(
                'signals: L.layerGroup().addTo(map)',
                'signals: L.layerGroup().addTo(map),\n            risk: L.layerGroup().addTo(map)'
            )

        # Add JS fetch for risk zones
        if '/api/risk-zones' not in html:
            js_logic = '''
        // ── Load Risk Zones ────────────────────────────────────────
        fetch('/api/risk-zones')
            .then(r => r.json())
            .then(data => {
                data.features.forEach(f => {
                    const p = f.properties, c = f.geometry.coordinates;
                    const colors = { 'High Risk': '#ef4444', 'Medium Risk': '#f59e0b', 'Low Risk': '#10b981' };
                    
                    // Use a slightly larger, translucent circle for risk zones to cover an "area"
                    const marker = L.circle([c[1], c[0]], {
                        color: colors[p.risk_level],
                        fillColor: colors[p.risk_level],
                        fillOpacity: 0.35,
                        weight: 2,
                        radius: 800 // 800 meters radius
                    });
                    
                    marker.bindPopup(`
                        <div style="font-family: Inter; padding: 4px;">
                            <h3 style="margin:0 0 8px 0; font-size:1.05rem;">⚠️ ${p.area}</h3>
                            <div style="margin-bottom:4px;">Risk Level: <strong style="color:${colors[p.risk_level]}">${p.risk_level}</strong></div>
                            <div>Accident Count: <strong>${p.count}</strong></div>
                        </div>
                    `);
                    layers.risk.addLayer(marker);
                });
            }).catch(err => console.error("Risk Zone Error: ", err));
'''
            html = html.replace(
                '// ── Helper: circle marker ────────────────────────────────',
                js_logic + '\n        // ── Helper: circle marker ────────────────────────────────'
            )

        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print("Modified index.html.")
    except Exception as e:
        print("index.html modification failed:", e)


if __name__ == '__main__':
    run_patch()
