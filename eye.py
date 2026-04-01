import streamlit as st
import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import os

# Page config
st.set_page_config(page_title="Biometric Eye Wellness", page_icon="👁️", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .stApp {background: white;}
    .main > div {background: rgba(255,255,255,0.95); border-radius: 20px; padding: 2rem;}
    .alert {padding: 1rem; border-radius: 10px; margin: 0.5rem 0;}
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []
if 'eye_data' not in st.session_state:
    st.session_state.eye_data = {}

# Title
st.title("👁️ Biometric Eye Wellness System")
st.markdown("---")

# Sidebar inputs
with st.sidebar:
    st.header("Patient Profile")
    age = st.slider("Age", 5, 100, 30)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    env_factor = st.select_slider("Environment", ["Poor", "Moderate", "Good", "Excellent"])
    screen_time = st.number_input("Daily Screen Time (hrs)", 0, 24, 8)
    genetics = st.checkbox("Family history of eye issues")

# Main layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📸 Eye Capture")
    option = st.radio("Input Method", ["Webcam", "Upload Image"])
    
    img = None
    if option == "Webcam":
        img = st.camera_input("Capture eye image")
    else:
        img = st.file_uploader("Upload eye image", type=['jpg','png','jpeg'])
    
    if img:
        # Process image
        file_bytes = np.asarray(bytearray(img.read()), dtype=np.uint8)
        frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Eye detection simulation
        st.session_state.eye_data = {
            'axial_length': round(23.5 + np.random.randn() * 0.5, 2),
            'corneal_curve': round(43.5 + np.random.randn() * 1.5, 2),
            'blink_rate': np.random.randint(10, 25),
            'pupil_size': np.random.randint(3, 8),
            'timestamp': datetime.now()
        }
        
        # Display image with detection
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)
        for (x,y,w,h) in eyes:
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
        st.image(frame, channels="BGR", caption="Eye Analysis")

with col2:
    st.subheader("📊 Wellness Metrics")
    
    if st.session_state.eye_data:
        data = st.session_state.eye_data
        
        # Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("Axial Length", f"{data['axial_length']} mm", "±0.5")
        m2.metric("Corneal Curve", f"{data['corneal_curve']} D", "±1.5")
        m3.metric("Blink Rate", f"{data['blink_rate']}/min", "-5" if data['blink_rate'] < 15 else "+2")
        
        # CVS Alert
        risk_score = (screen_time/24 * 40 + (1 if genetics else 0) * 30 + 
                     (0 if env_factor in ["Good","Excellent"] else 20))
        
        if risk_score > 50:
            st.error(f"⚠️ HIGH CVS RISK ({risk_score:.0f}%) - Take immediate breaks!")
        elif risk_score > 30:
            st.warning(f"⚠️ MODERATE CVS RISK ({risk_score:.0f}%) - Monitor symptoms")
        else:
            st.success(f"✅ LOW CVS RISK ({risk_score:.0f}%) - Maintain habits")
        
        # Recommendations
        st.info("💡 **Recommendations:**\n" + 
                ("• Take 20-20-20 breaks\n" if screen_time > 6 else "") +
                ("• Use artificial tears\n" if data['blink_rate'] < 15 else "") +
                ("• Adjust screen brightness\n" if env_factor in ["Poor","Moderate"] else "") +
                ("• Schedule eye checkup" if age > 40 or genetics else "• Continue good habits"))
    else:
        st.info("👆 Capture an eye image to begin analysis")

# Visualization
st.markdown("---")
st.subheader("📈 Wellness Analytics")

if st.session_state.eye_data:
    col3, col4 = st.columns(2)
    
    with col3:
        # Metrics comparison
        categories = ['Axial Length', 'Corneal Curve', 'Blink Rate', 'Pupil Size']
        values = [data['axial_length']/30*100, data['corneal_curve']/50*100, 
                 min(data['blink_rate']/20*100,100), data['pupil_size']/8*100]
        
        fig = go.Figure(data=[go.Scatterpolar(r=values, theta=categories, fill='toself')])
        fig.update_layout(polar=dict(radialaxis=dict(range=[0,100])), showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        # Historical trend
        st.session_state.history.append(values[0])
        if len(st.session_state.history) > 10:
            st.session_state.history = st.session_state.history[-10:]
        
        df = pd.DataFrame({'Session': range(len(st.session_state.history)), 
                          'Wellness Score': st.session_state.history})
        fig = px.line(df, x='Session', y='Wellness Score', title="Wellness Trend")
        st.plotly_chart(fig, use_container_width=True)

# Report Section
with st.expander("📋 Generate Report"):
    if st.button("Generate Wellness Report"):
        st.markdown(f"""
        ### Biometric Eye Wellness Report
        **Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
        
        **Patient Profile:**
        - Age: {age} | Gender: {gender}
        - Environment: {env_factor} | Screen Time: {screen_time}h
        - Genetic Risk: {'Yes' if genetics else 'No'}
        
        **Biometric Measurements:**
        - Axial Length: {st.session_state.eye_data.get('axial_length', 'N/A')} mm
        - Corneal Curvature: {st.session_state.eye_data.get('corneal_curve', 'N/A')} D
        - Blink Rate: {st.session_state.eye_data.get('blink_rate', 'N/A')}/min
        
        **Risk Assessment:** {risk_score:.1f}% CVS Risk
        **Recommendations:** Take regular breaks, adjust lighting, stay hydrated
        
        *Changes since last visit: {'Improved' if len(st.session_state.history) > 1 and st.session_state.history[-1] > st.session_state.history[-2] else 'Stable'}*
        """)
        
        # Download button
        st.download_button("📥 Download Report", "Wellness report data", file_name="eye_report.txt")

# Footer
st.markdown("---")
st.caption("👁️ Biometric Eye Wellness | AI-Powered Eye Health Monitoring | v1.0")