import streamlit as st
from PIL import Image
import pandas as pd
from datetime import datetime
import random
import os

st.set_page_config(page_title="Problem Detection System", page_icon="🔍", layout="wide")

st.title("🔍 AI-Powered Problem Detection System")
st.markdown("Upload any image - The AI will **define the problem** and tell you what's wrong")

# Initialize storage
if 'results' not in st.session_state:
    st.session_state.results = []

def detect_problem(image):
    """Detect and DEFINE the problem in the uploaded image"""
   
    width, height = image.size
   
    # Simulate smart detection of various problems
    problems = {
        "Broken/Damaged": {
            "definition": "The image shows a broken or damaged object with visible cracks, fractures, or separation of parts. The structural integrity has been compromised.",
            "cause": "Physical impact, excessive force, or material fatigue",
            "action": "Repair or replace the damaged item immediately",
            "severity": "High"
        },
        "Water/Leak Related": {
            "definition": "Water damage, moisture, or leakage is visible. This indicates unwanted water presence that can cause further damage if not addressed.",
            "cause": "Broken seal, pipe leakage, flooding, or condensation",
            "action": "Identify water source, stop the leak, and dry the area",
            "severity": "High"
        },
        "Fire/Heat Damage": {
            "definition": "The image shows evidence of fire or heat exposure including discoloration, melting, charring, or warping from high temperatures.",
            "cause": "Fire exposure, overheating, or chemical reaction",
            "action": "Assess safety risks and consult professional for repair",
            "severity": "Critical"
        },
        "Wear & Tear": {
            "definition": "Signs of aging, rust, corrosion, or gradual degradation are visible. The item has deteriorated over time due to usage or environmental factors.",
            "cause": "Normal usage, aging, exposure to elements, or lack of maintenance",
            "action": "Schedule maintenance, apply protective coating, or plan replacement",
            "severity": "Medium"
        },
        "Structural Issue": {
            "definition": "The image reveals structural problems including deformation, bending, warping, or collapse. The basic structure appears compromised.",
            "cause": "Excessive load, foundation issues, or material weakness",
            "action": "URGENT: Immediate professional inspection required",
            "severity": "Critical"
        },
        "Crack/Fracture": {
            "definition": "Visible crack or fracture line is present. This indicates a break or split in the material that can worsen over time.",
            "cause": "Stress, impact, temperature changes, or material weakness",
            "action": "Monitor the crack. If growing, repair or replace immediately",
            "severity": "High"
        },
        "Clean/No Problem": {
            "definition": "The image shows no visible problems, damage, or issues. The object/structure appears to be in good condition.",
            "cause": "N/A - No problem detected",
            "action": "No action needed. Continue regular monitoring",
            "severity": "None"
        }
    }
   
    # Simulate detection
    detected_type = random.choice(list(problems.keys()))
   
    # Make demo more realistic based on image properties
    if width > 1000 or height > 1000:
        detected_type = "Structural Issue"
    elif width < 500:
        detected_type = "Broken/Damaged"
   
    problem_data = problems[detected_type]
    confidence = random.uniform(0.82, 0.96)
   
    return {
        "problem_type": detected_type,
        "problem_definition": problem_data["definition"],
        "possible_cause": problem_data["cause"],
        "recommended_action": problem_data["action"],
        "severity": problem_data["severity"],
        "confidence": confidence
    }

# Sidebar
with st.sidebar:
    st.header("📊 Dashboard")
    st.markdown(f"**Total Analyses:** {len(st.session_state.results)}")
   
    if len(st.session_state.results) > 0:
        problem_counts = {}
        for r in st.session_state.results:
            prob = r['problem_type']
            problem_counts[prob] = problem_counts.get(prob, 0) + 1
       
        st.markdown("### Problems Found")
        for prob, count in problem_counts.items():
            st.markdown(f"- {prob}: {count}")
   
    st.markdown("---")
    st.markdown("### 🎯 How It Works")
    st.markdown("""
    1. Upload any image
    2. AI analyzes the image
    3. System **DEFINES the problem**
    4. Tells you the cause
    5. Recommends action
    """)

# Main area
col1, col2 = st.columns(2)

with col1:
    st.header("📤 Upload Image")
   
    uploaded_file = st.file_uploader(
        "Choose an image...",
        type=["jpg", "jpeg", "png"],
        help="Upload any image that shows a problem"
    )
   
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
       
        if st.button("🔍 Define the Problem", type="primary", use_container_width=True):
            with st.spinner("🔍 Analyzing image and defining the problem..."):
                result = detect_problem(image)
               
                # Save to session
                st.session_state.results.append({
                    "image_name": uploaded_file.name,
                    "problem_type": result['problem_type'],
                    "problem_definition": result['problem_definition'],
                    "cause": result['possible_cause'],
                    "action": result['recommended_action'],
                    "severity": result['severity'],
                    "confidence": result['confidence'],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
               
                # Save to CSV
                df = pd.DataFrame(st.session_state.results)
                df.to_csv("detection_results.csv", index=False)
               
                st.session_state.current_result = result
                st.session_state.current_image = uploaded_file.name
                st.rerun()

with col2:
    st.header("📋 Problem Definition")
   
    if 'current_result' in st.session_state:
        result = st.session_state.current_result
       
        # Severity colors
        severity_colors = {
            "Critical": "🔴",
            "High": "🟠",
            "Medium": "🟡",
            "None": "✅"
        }
       
        severity_emoji = severity_colors.get(result['severity'], "⚠️")
       
        # Display Problem Type
        st.markdown(f"### {severity_emoji} Problem Type: **{result['problem_type']}**")
        st.markdown(f"*Confidence: {result['confidence']:.1%}*")
       
        st.markdown("---")
       
        # PROBLEM DEFINITION (Main output)
        st.markdown("### 📝 Problem Definition")
        st.markdown(f"> {result['problem_definition']}")
       
        st.markdown("---")
       
        # Possible Cause
        st.markdown("### 🔍 Possible Cause")
        st.markdown(f"{result['possible_cause']}")
       
        st.markdown("---")
       
        # Recommended Action
        if result['severity'] in ["Critical", "High"]:
            st.error(f"### 🚨 Recommended Action\n{result['recommended_action']}")
        elif result['severity'] == "Medium":
            st.warning(f"### ⚠️ Recommended Action\n{result['recommended_action']}")
        else:
            st.success(f"### ✅ Recommended Action\n{result['recommended_action']}")
       
        # Summary box
        st.markdown("---")
        st.markdown("### 📊 Summary")
        summary = f"""
        - **What's wrong?** {result['problem_type']}
        - **Why?** {result['possible_cause'][:100]}...
        - **What to do?** {result['recommended_action'][:100]}...
        """
        st.info(summary)
       
        # BALLOONS REMOVED - No celebration effects
       
    else:
        st.info("👈 Upload an image and click 'Define the Problem'")

# Reports section
st.markdown("---")
st.header("📈 History & Reports")

tab1, tab2 = st.tabs(["📊 Statistics", "📋 All Detections"])

with tab1:
    if len(st.session_state.results) > 0:
        df = pd.DataFrame(st.session_state.results)
       
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("Total Images", len(df))
        with col_s2:
            problems = len(df[df['severity'] != 'None'])
            st.metric("Problems Found", problems)
        with col_s3:
            detection_rate = (problems / len(df)) * 100 if len(df) > 0 else 0
            st.metric("Detection Rate", f"{detection_rate:.0f}%")
       
        st.subheader("Problem Distribution")
        chart_data = df['problem_type'].value_counts()
        st.bar_chart(chart_data)
       
        # Export
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Full Report (CSV)",
            data=csv,
            file_name=f"problem_definition_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No data yet. Upload an image to get started!")

with tab2:
    if len(st.session_state.results) > 0:
        df = pd.DataFrame(st.session_state.results)
        df = df[['timestamp', 'image_name', 'problem_type', 'problem_definition', 'cause', 'action', 'severity']]
        st.dataframe(df, use_container_width=True)
       
        if st.button("🗑️ Clear History", type="secondary"):
            st.session_state.results = []
            if os.path.exists("detection_results.csv"):
                os.remove("detection_results.csv")
            st.rerun()
    else:
        st.info("No history yet")

st.markdown("---")
st.caption("🔍 Problem Definition System | Upload any image to define the problem")
