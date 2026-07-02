
import pandas as pd # type: ignore
import numpy as np # type: ignore
from sklearn.ensemble import RandomForestClassifier # type: ignore
from sklearn.preprocessing import LabelEncoder # type: ignore
import pickle
import os

# Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'Accident_prediction.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'road_condition_model.pkl')
ENCODER_PATH = os.path.join(BASE_DIR, 'models', 'road_encoders.pkl')

# Feature columns for Road Condition prediction
FEATURES = ['Weather Conditions', 'Lighting Conditions', 'Accident Location Details', 'Time of Day']
TARGET = 'Road Condition'

def train_road_model():
    """Trains the Random Forest model for Road Condition prediction."""
    print("Starting Road Condition Model Training...")
    
    if not os.path.exists(DATASET_PATH):
        print(f"Error: Dataset not found at {DATASET_PATH}")
        return False

    # Load data
    df = pd.read_csv(DATASET_PATH)
    
    # Ensure all required columns exist
    missing_cols = [col for col in FEATURES + [TARGET] if col not in df.columns]
    if missing_cols:
        print(f"Error: Missing columns in dataset: {missing_cols}")
        return False

    # Preprocessing
    df = df[FEATURES + [TARGET]].dropna()
    
    encoders = {}
    X = pd.DataFrame()
    
    for col in FEATURES:
        le = LabelEncoder()
        X[col] = le.fit_transform(df[col].astype(str))
        encoders[col] = le
        
    target_le = LabelEncoder()
    y = target_le.fit_transform(df[TARGET].astype(str))
    encoders['target'] = target_le
    
    # Model Training
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    # Save Model & Encoders
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    with open(ENCODER_PATH, 'wb') as f:
        pickle.dump(encoders, f)
        
    print(f"Road Condition Model trained and saved to {MODEL_PATH}")
    return True

def predict_road_condition(input_data):
    """
    Predicts road condition based on input factors.
    input_data: dict with keys matching FEATURES
    """
    try:
        if not os.path.exists(MODEL_PATH) or not os.path.exists(ENCODER_PATH):
            return {"error": "Model files not found. Please train the model first."}

        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(ENCODER_PATH, 'rb') as f:
            encoders = pickle.load(f)

        # Prepare input
        encoded_input = []
        for col in FEATURES:
            val = str(input_data.get(col, 'Unknown'))
            le = encoders[col]
            
            # Handle unseen labels gracefully
            if val not in le.classes_:
                # Use the first class as fallback or most frequent (simplification for final year project)
                encoded_val = 0 
            else:
                encoded_val = le.transform([val])[0]
            encoded_input.append(encoded_val)

        # Predict
        pred_idx = model.predict([encoded_input])[0]
        prediction = encoders['target'].inverse_transform([pred_idx])[0]
        
        # Get probabilities for confidence
        probs = model.predict_proba([encoded_input])[0]
        confidence = round(float(np.max(probs) * 100), 2)

        return {
            "prediction": prediction,
            "confidence": confidence,
            "status": "Success"
        }

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    train_road_model()
