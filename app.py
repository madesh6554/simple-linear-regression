import streamlit as st
import numpy as np
import pickle

# Load model
with open("slr_tips_model11.pkl", "rb") as f:
    model = pickle.load(f)

st.title("💰 Tip Prediction App")

bill = st.number_input("Enter Total Bill Amount", min_value=0.0)

if st.button("Predict Tip"):
    prediction = model.predict(np.array([[bill]]))
    st.success(f"Predicted Tip: ₹ {prediction[0]:.2f}")
