# Smart Road Safety & Degradation Analysis System 🛣️🧠

An Advanced AI-Powered Intelligent Transport Decision Support System designed to enhance road safety through predictive modeling and real-time risk visualization.

## 🌟 Key Features & Intelligence

### 1. Weighted Risk Scoring
I implemented weighted risk scoring by assigning different weights to **Severity**, **Weather**, and **Road Condition** to calculate an overall **Risk Score (0–100)**, highlighting high-risk zones clearly for better decision support.

### 2. Context-Aware Safety Recommendations
The dashboard automatically provides location-specific safety recommendations, such as speed alerts, lane caution, or warning signs, based on the predicted risk level of the current scenario.

### 3. Real-Time Interactive Dashboard
I used **Chart.js** and **Leaflet.js** to visualize district-wise accident counts, severity distribution, and the direct impact of weather/lighting in real time through an interactive, glassmorphism UI.

### 4. Multi-Dataset Integration
I integrated the **US Accidents dataset** with the **Indian highways dataset** to perform robust comparative analysis and validate the machine learning model's performance across different geographic regions.

### 5. Predictive Modal / User Interaction
The system allows users to input custom accident scenarios, providing live predictions of accident severity and risk scores through an interactive, non-refreshing sliding modal.

### 6. Road Degradation Prediction
By combining **K-Means clustering** and **Random Forest**, the system predicts road surface conditions (Dry, Wet, Damaged) to help road safety authorities prioritize maintenance and safety actions.

### 7. Smart Alerts & Notifications
High-risk accident zones trigger real-time alerts via dashboard pop-ups or notifications, enabling road safety authorities to take proactive preventive measures.

---

## 🛠️ Technology Stack
- **Backend**: Python (Flask Framework)
- **ML Algorithms**: Random Forest Classifier, K-Means Clustering
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript (ES6)
- **Visuals**: Leaflet.js (Geospatial), Chart.js (Analytics)

## 🚀 How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Run the application: `python app.py`
3. Access the dashboard at: `http://localhost:5000`

---
*Developed for Final Year Project - AI & Machine Learning Specialization.*
