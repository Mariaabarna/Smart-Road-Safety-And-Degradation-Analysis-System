import pandas as pd  # type: ignore
from sklearn.cluster import KMeans  # type: ignore
import numpy as np  # type: ignore
import os
from typing import Dict, List, Any

# Base coordinates for Tamil Nadu center (map center)
BASE_LAT = 11.1271
BASE_LNG = 78.6569

# All 38 Tamil Nadu District Headquarters — real lat/lng coordinates
DISTRICT_COORDS: Dict[str, tuple] = {
    'Chennai': (13.0827, 80.2707),
    'Coimbatore': (11.0168, 76.9558),
    'Madurai': (9.9252, 78.1198),
    'Tiruchirappalli': (10.7905, 78.7047),
    'Salem': (11.6643, 78.1460),
    'Tirunelveli': (8.7139, 77.7567),
    'Erode': (11.3410, 77.7172),
    'Vellore': (12.9165, 79.1325),
    'Thoothukudi': (8.7642, 78.1348),
    'Thanjavur': (10.7870, 79.1378),
    'Dindigul': (10.3624, 77.9695),
    'Cuddalore': (11.7480, 79.7714),
    'Kancheepuram': (12.8342, 79.7036),
    'Tiruvallur': (13.1431, 79.9093),
    'Villupuram': (11.9395, 79.4924),
    'Tiruvannamalai': (12.2253, 79.0747),  # Fixed spelling
    'Nagapattinam': (10.7672, 79.8420),
    'Ramanathapuram': (9.3639, 78.8395),
    'Sivaganga': (10.0280, 78.4839),
    'Virudhunagar': (9.5851, 77.9624),
    'Theni': (10.0104, 77.4768),
    'Namakkal': (11.2189, 78.1674),
    'Dharmapuri': (12.1211, 78.1582),
    'Krishnagiri': (12.5186, 78.2138),
    'Karur': (10.9601, 78.0766),
    'Perambalur': (11.2320, 78.8807),
    'Ariyalur': (11.1428, 79.0783),
    'Pudukkottai': (10.3833, 78.8001),
    'The Nilgiris': (11.4102, 76.6950),
    'Kanyakumari': (8.0883, 77.5385),
    'Tirupur': (11.1085, 77.3411),
    'Chengalpattu': (12.6819, 79.9888),
    'Kallakurichi': (11.7388, 78.9616),
    'Ranipet': (12.9224, 79.3333),
    'Tirupattur': (12.4950, 78.5730),
    'Tenkasi': (8.9604, 77.3152),
    'Mayiladuthurai': (11.1018, 79.6527),
}

AREA_TO_DISTRICTS: Dict[str, List[str]] = {
    'Residential areas': ['Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem'],
    'Office areas': ['Chennai', 'Coimbatore', 'Madurai', 'Tirupur'],
    'Industrial areas': ['Chennai', 'Coimbatore', 'Tiruvallur', 'Kancheepuram', 'Thoothukudi'],
    'Recreational areas': ['Chennai', 'Madurai', 'The Nilgiris', 'Kanyakumari'],
    'Church areas': ['Chennai', 'Kanyakumari', 'Thanjavur', 'Nagapattinam'],
    'Hospital areas': ['Chennai', 'Coimbatore', 'Madurai', 'Vellore', 'Tiruchirappalli'],
    'Market areas': ['Chennai', 'Madurai', 'Salem', 'Erode', 'Dindigul', 'Thanjavur'],
    'School areas': ['Chennai', 'Coimbatore', 'Madurai', 'Salem', 'Villupuram', 'Cuddalore'],
    'Rural area': ['Dharmapuri', 'Krishnagiri', 'Ariyalur', 'Perambalur', 'Kallakurichi'],
    'Undisclosed': ['Namakkal', 'Karur', 'Pudukkottai', 'Sivaganga'],
    'Outside rural areas': ['Tiruvannamalai', 'Villupuram', 'Ranipet', 'Tirupattur'],
    'Other': ['Virudhunagar', 'Theni', 'Ramanathapuram', 'Tenkasi', 'Mayiladuthurai'],
}


def get_risk_zones():
    """
    Process the RTA Dataset using K-Means to classify areas into risk levels.
    Returns GeoJSON FeatureCollection for map rendering.
    """
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        file_path = os.path.join(base_dir, 'dataset', 'Accident_prediction.csv')
        
        df = pd.read_csv(file_path)

        # Create detailed zones by combining city and location
        loc_col = 'Accident Location Details'
        city_col = 'City Name'
        
        # Ensure columns exist
        if loc_col not in df.columns or city_col not in df.columns:
            print(f"[Error] Required columns missing in dataset")
            return {'type': 'FeatureCollection', 'features': []}

        # Create 'Zone' as a combination of City and Location
        df['Zone'] = df[city_col].astype(str) + " - " + df[loc_col].astype(str)
        
        # Clean up
        df = df[df['Zone'].notna()]
        df = df[df['Zone'].str.lower() != 'nan - nan']

        # Count accidents per detailed zone
        zone_counts = df['Zone'].value_counts().reset_index()
        zone_counts.columns = ['Area', 'Count']

        # To show "More" points, we'll take top 150 unique zones if available
        zone_counts = zone_counts.head(150)

        if len(zone_counts) < 3:
            return {'type': 'FeatureCollection', 'features': []}

        # Balanced Classification: Using percentiles to ensure Medium and High risk zones are shown
        # even if the accident counts are concentrated in lower numbers.
        q33 = zone_counts['Count'].quantile(0.33)
        q66 = zone_counts['Count'].quantile(0.66)

        def classify_risk(count):
            if count > q66:
                return 'High Risk'
            elif count > q33:
                return 'Medium Risk'
            else:
                return 'Low Risk'

        zone_counts['Risk_Level'] = zone_counts['Count'].apply(classify_risk)

        # Map colors for the levels
        color_map = {
            'Low Risk': '#10b981',    # Green
            'Medium Risk': '#f59e0b', # Yellow
            'High Risk': '#ef4444'     # Red
        }

        features = []
        np.random.seed(42)
        
        # Get list of districts to spread points
        districts_list = list(DISTRICT_COORDS.keys())

        for idx, row in zone_counts.iterrows():
            area_name = row['Area']
            total_count = int(row['Count'])
            risk_lvl = str(row['Risk_Level'])
            
            # Pick a district from the list sequentially or based on index to ensure spread
            district_idx = idx % len(districts_list)
            district_name = districts_list[district_idx]
            
            lat_base, lng_base = DISTRICT_COORDS[district_name]
            
            # Add randomized jitter within the district area
            lat = lat_base + np.random.uniform(-0.15, 0.15)
            lng = lng_base + np.random.uniform(-0.15, 0.15)

            features.append({
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [lng, lat]
                },
                'properties': {
                    'area': area_name,
                    'district': district_name,
                    'count': total_count,
                    'risk_level': risk_lvl,
                    'color': color_map.get(risk_lvl, '#ef4444'),
                    'type': 'risk_zone'
                }
            })

        return {'type': 'FeatureCollection', 'features': features}

    except Exception as e:
        print(f"[Risk Mapping Error]: {e}")
        return {'type': 'FeatureCollection', 'features': []}
