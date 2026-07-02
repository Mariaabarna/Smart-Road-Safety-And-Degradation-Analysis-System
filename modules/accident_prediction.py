import streamlit as st
import pandas as pd
import joblib
import folium
from streamlit_folium import st_folium

# Page Title
st.title("🚦 Smart Road Safety & Accident Prediction System")

# Load Model
model = joblib.load("accident_model.pkl")

st.sidebar.header("Enter Road Conditions")

# User Inputs
traffic = st.sidebar.selectbox("Traffic Level", ["Low", "Medium", "High"])
weather = st.sidebar.selectbox("Weather Condition", ["Clear", "Rain", "Fog"])
lighting = st.sidebar.selectbox("Lighting Condition", ["Day", "Night"])
road_type = st.sidebar.selectbox("Road Type", ["Highway", "City Road", "Village Road"])

# Convert Input to DataFrame
input_data = pd.DataFrame({
    "traffic": [traffic],
    "weather": [weather],
    "lighting": [lighting],
    "road_type": [road_type]
})

# Encode inputs (example encoding)
input_data.replace({
    "traffic": {"Low":0, "Medium":1, "High":2},
    "weather": {"Clear":0, "Rain":1, "Fog":2},
    "lighting": {"Day":0, "Night":1},
    "road_type": {"Highway":0, "City Road":1, "Village Road":2}
}, inplace=True)

# Predict Button
if st.button("Predict Accident Severity"):

    prediction = model.predict(input_data)[0]

    st.subheader("Prediction Result")

    # Accident Alert System
    if prediction == "Minor":
        st.success("🟢 Low Accident Risk")

    elif prediction == "Serious":
        st.warning("🟠 Medium Accident Risk! Drive Carefully")

    elif prediction == "Fatal":
        st.error("🔴 High Accident Risk! Emergency Assistance Required")

    # Emergency Response System
    if prediction == "Serious" or prediction == "Fatal":

        st.subheader("🚑 Emergency Services Nearby")

        st.write("🏥 Nearest Hospital: Government Hospital (2 km)")
        st.write("🚓 Nearest Police Station: Central Police Station (1.5 km)")
        st.write("🚑 Ambulance Service Available")

        # Map
        st.subheader("📍 Accident Location Map")

        m = folium.Map(location=[8.7642, 78.1348], zoom_start=13)

        # Accident Marker
        folium.Marker(
            [8.7642, 78.1348],
            popup="⚠ Accident Location",
            icon=folium.Icon(color="red")
        ).add_to(m)

        # Hospital Marker
        folium.Marker(
            [8.7700, 78.1400],
            popup="🏥 Government Hospital",
            icon=folium.Icon(color="green")
        ).add_to(m)

        # Police Marker
        folium.Marker(
            [8.7600, 78.1300],
            popup="🚓 Police Station",
            icon=folium.Icon(color="blue")
        ).add_to(m)

        st_folium(m, width=700)