import streamlit as st
from PIL import Image
import os
import pandas as pd
from datetime import datetime
import requests
import time
import socket

# ============================================
# 🔑 PASTE YOUR API KEY HERE
# ============================================
HUGGINGFACE_API_KEY = "hf_lzMBmOrHNUcPMqxtsBRgFimRfRAvDwxJJdstre"
# ============================================

st.set_page_config(page_title="Pipe Inspection System", page_icon="🔧", layout="wide")

st.title("🔧 AI-Powered Pipe Inspection System")
st.markdown("Upload a pipe image to detect leaks, blockages, or damage")

# Session state
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
if 'current_result' not in st.session_state:
    st.session_state.current_result = None

def test_connection():
    """Test if Hugging Face is reachable"""
    try:
        socket.gethostbyname('api-inference.huggingface.co')
        return True
    except:
        return False

def analyze_with_api(image_path, api_key):
    """Analyze image using Hugging Face API"""
    
    # First test connection
    if not test_connection():
        return {
            "description": "Cannot reach Hugging Face. Please use VPN or try the Demo App.",
            "confidence": 0,
            "category": "Connection Error",
            "success": False
        }
    
    api_url = "https://api-inference.huggingface.co/models/Salesforce/blip-image-captioning-base"
    
    with open(image_path, "rb") as f:
        image_data = f.read()
    
    headers = {"Authorization": f"Bearer {api_key}"}
    
    try:
        # Try with timeout
        response = requests.post(api_url, headers=headers, data=image_data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                description = result[0].get('generated_text', str(result[0]))
            else:
                description = str(result)
            
            # Classify
            text_lower = description.lower()
            if any(w in text_lower for w in ['leak', 'water', 'drip', 'wet']):
                category = "Leak"
            elif any(w in text_lower for w in ['block', 'clog', 'stuck']):
                category = "Blockage"
            elif any(w in text_lower for w in ['crack', 'break', 'damage', 'fracture']):
                category = "Broken Pipe"
            else:
                category = "Normal"
            
            return {
                "description": description,
                "confidence": 0.85,
                "category": category,
                "success": True
            }
        else:
            return {
                "description": f"API Error: {response.status_code}",
                "confidence": 0,
                "category": "Error",
                "success": False
            }
            
    except requests.exceptions.ConnectionError:
        return {
            "description": "Connection failed. Check internet or use VPN.",
            "confidence": 0,
            "category": "Connection Error",
            "success": False
        }
    except Exception as e:
        return {
            "description": f"Error: {str(e)[:100]}",
            "confidence": 0,
            "category": "Error",
            "success": False
        }

col1, col2 = st.columns(2)

with col1:
    st.header("📤 Upload Image")
    uploaded_file = st.file_uploader("Choose a pipe image...", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        temp_path = f"temp_{uploaded_file.name}"
        image.save(temp_path)
        
        if st.button("🔍 Analyze Image", type="primary"):
            if HUGGINGFACE_API_KEY == "hf_your_actual_api_key_here":
                st.error("❌ Please add your API key in the code (line 9)")
            else:
                with st.spinner("Analyzing..."):
                    result = analyze_with_api(temp_path, HUGGINGFACE_API_KEY)
                    st.session_state.analysis_done = True
                    st.session_state.current_result = result
                    
                    if result['success']:
                        # Save to Excel
                        try:
                            df = pd.DataFrame([{
                                "Image": uploaded_file.name,
                                "Issue": result['description'],
                                "Category": result['category'],
                                "Confidence": result['confidence'],
                                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            }])
                            if os.path.exists("results.xlsx"):
                                existing = pd.read_excel("results.xlsx")
                                df = pd.concat([existing, df])
                            df.to_excel("results.xlsx", index=False)
                            st.success("✅ Saved to Excel")
                        except:
                            pass
                    
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                    st.rerun()

with col2:
    st.header("📊 Results")
    if st.session_state.analysis_done and st.session_state.current_result:
        result = st.session_state.current_result
        if result['success']:
            st.success(f"✅ {result['category']}")
            st.metric("Confidence", f"{result['confidence']:.1%}")
            st.info(result['description'])
        else:
            st.error(f"❌ {result['category']}")
            st.warning(result['description'])
            st.info("💡 Try: VPN, mobile hotspot, or `streamlit run demo_app.py`")
    else:
        st.info("Upload an image and click Analyze")

st.markdown("---")
st.caption("🔧 Pipe Inspection System")  


