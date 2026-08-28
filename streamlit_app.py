import streamlit as st
import requests
import json
import time
from io import BytesIO
from PIL import Image

# ---------------------------------------------------------
# Page Configuration & Modern Theme
# ---------------------------------------------------------
st.set_page_config(
    page_title="Netra Vision - Crop Health & Disease Diagnostic AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern, premium styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #10b981 0%, #047857 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(16, 185, 129, 0.2);
    }
    
    .main-header h1 {
        color: white !important;
        font-size: 2.3rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        color: #d1fae5;
        font-size: 1.05rem;
        margin-top: 0.5rem;
        margin-bottom: 0;
    }

    .metric-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 1rem;
        transition: transform 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
    }

    .badge {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .badge-healthy {
        background-color: #d1fae5;
        color: #065f46;
        border: 1px solid #a7f3d0;
    }

    .badge-mild {
        background-color: #fef3c7;
        color: #92400e;
        border: 1px solid #fde68a;
    }

    .badge-moderate {
        background-color: #ffedd5;
        color: #9a3412;
        border: 1px solid #fed7aa;
    }

    .badge-severe {
        background-color: #fee2e2;
        color: #991b1b;
        border: 1px solid #fecaca;
    }

    .result-section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .treatment-box {
        background-color: #f0fdf4;
        border-left: 4px solid #10b981;
        padding: 1.25rem;
        border-radius: 0 10px 10px 0;
        margin-top: 1rem;
        color: #166534;
        font-size: 0.95rem;
        line-height: 1.6;
    }

    .prevent-item {
        background: #f8fafc;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        border: 1px solid #f1f5f9;
        display: flex;
        align-items: flex-start;
        gap: 0.6rem;
        font-size: 0.95rem;
        color: #334155;
    }

    .stButton>button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-size: 1rem;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
        transition: all 0.2s ease;
    }

    .stButton>button:hover {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        box-shadow: 0 6px 16px rgba(16, 185, 129, 0.35);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Sidebar Configuration & Backend Status
# ---------------------------------------------------------
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1574943320219-553eb213f72d?auto=format&fit=crop&w=400&q=80", use_container_width=True)
    st.markdown("### ⚙️ API Configuration")
    
    api_base_url = st.text_input(
        "FastAPI Backend URL",
        value="http://127.0.0.1:8000",
        help="The URL where your Netra Vision FastAPI server is running"
    )
    
    analyse_endpoint = f"{api_base_url.rstrip('/')}/analyse/"
    health_endpoint = f"{api_base_url.rstrip('/')}/"
    
    # Check backend health
    st.markdown("---")
    st.markdown("### 🔌 Backend Status")
    try:
        health_resp = requests.get(health_endpoint, timeout=2)
        if health_resp.status_code == 200:
            st.success("🟢 FastAPI Backend Connected")
            api_info = health_resp.json()
            st.caption(f"**Version:** {api_info.get('version', '1.0.0')}")
        else:
            st.warning(f"🟡 Backend returned status {health_resp.status_code}")
    except Exception:
        st.error("🔴 Backend Offline (Start `uvicorn app.main:app --reload`)")
    
    st.markdown("---")
    st.markdown("### 📖 About Netra Vision")
    st.markdown(
        """
        **Netra Vision** uses advanced Gemini Vision AI to identify plant diseases,
        estimate damage severity, and formulate detailed organic & chemical treatment plans.
        """
    )

# ---------------------------------------------------------
# Header Section
# ---------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🌿 Netra Vision AI</h1>
    <p>Real-time AI-powered crop leaf disease diagnosis, treatment recommendations & crop health analytics.</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Main Content Area: Input & Analysis
# ---------------------------------------------------------
col_left, col_right = st.columns([1, 1.3], gap="large")

with col_left:
    st.markdown("### 📤 Upload Crop / Leaf Image")
    
    input_method = st.radio(
        "Choose input source:",
        ["📁 Upload Image File", "📷 Take Photo with Camera"],
        horizontal=True
    )
    
    uploaded_file = None
    if input_method == "📁 Upload Image File":
        uploaded_file = st.file_uploader(
            "Select an image file (JPG, PNG, GIF, WEBP)",
            type=["jpg", "jpeg", "png", "webp", "gif"],
            help="Upload a clear close-up picture of the plant leaf or affected area."
        )
    else:
        uploaded_file = st.camera_input("Take a clear picture of the plant leaf")

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption=f"Selected: {uploaded_file.name}", use_container_width=True)
        
        analyze_btn = st.button("🔍 Diagnose Crop Health", use_container_width=True)
    else:
        st.info("💡 Please upload or capture an image of a plant leaf to start diagnostic analysis.")
        analyze_btn = False

with col_right:
    st.markdown("### 📋 Diagnostic Report")
    
    if uploaded_file is not None and analyze_btn:
        with st.spinner("🤖 Analyzing leaf with Gemini Vision AI... Please wait..."):
            try:
                # Seek to beginning of file
                uploaded_file.seek(0)
                file_bytes = uploaded_file.read()
                
                # Determine mime type
                mime_type = uploaded_file.type or "image/jpeg"
                
                files = {
                    "file": (uploaded_file.name, file_bytes, mime_type)
                }
                
                start_time = time.time()
                response = requests.post(analyse_endpoint, files=files, timeout=60)
                latency = round(time.time() - start_time, 2)
                
                if response.status_code == 200:
                    res_data = response.json()
                    st.session_state["last_analysis"] = res_data
                    st.session_state["last_latency"] = latency
                    st.success(f" Analysis completed in {latency}s!")
                else:
                    try:
                        error_detail = response.json().get("detail", response.text)
                    except Exception:
                        error_detail = response.text
                    st.error(f"❌ Analysis failed (HTTP {response.status_code}): {error_detail}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Unable to reach the FastAPI backend. Ensure `uvicorn app.main:app --reload` is running on port 8000.")
            except Exception as e:
                st.error(f"❌ Error occurred: {str(e)}")

    # Display Analysis Results
    if "last_analysis" in st.session_state and st.session_state["last_analysis"]:
        payload = st.session_state["last_analysis"]
        data = payload.get("data", {})
        
        disease_detected = data.get("disease_detected", False)
        disease_name = data.get("disease_name") or ("No Disease Detected (Healthy)" if not disease_detected else "Unknown Disease")
        severity = (data.get("severity") or "mild").lower()
        confidence = data.get("confidence_score", 0.0)
        disease_type = data.get("disease_type", "N/A")
        affected_part = data.get("affected_part", "N/A")
        crop_info = data.get("crop_info", {})
        treatment = data.get("recommended_treatment", "No specific treatment required.")
        preventive_measures = data.get("preventive_measures", [])
        ai_model = data.get("ai_model_used", "Gemini Vision")
        
        # Severity Badge selection
        if not disease_detected:
            badge_html = '<span class="badge badge-healthy">🌱 HEALTHY CROP</span>'
        elif severity == "severe":
            badge_html = '<span class="badge badge-severe">🚨 SEVERE INFECTION</span>'
        elif severity == "moderate":
            badge_html = '<span class="badge badge-moderate">⚠️ MODERATE DAMAGE</span>'
        else:
            badge_html = '<span class="badge badge-mild">⚡ MILD SYMPTOMS</span>'
        
        # Overview Cards
        st.markdown(f"""
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem;">
            <h2 style="margin: 0; color: #111827; font-size: 1.6rem; font-weight: 700;">{disease_name}</h2>
            {badge_html}
        </div>
        """, unsafe_allow_html=True)
        
        # Metric Counters
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            st.metric("Confidence", f"{int(confidence * 100)}%" if isinstance(confidence, (int, float)) else str(confidence))
        with m_col2:
            st.metric("Crop Identified", crop_info.get("crop_type", "N/A") if isinstance(crop_info, dict) else "N/A")
        with m_col3:
            st.metric("Disease Type", disease_type.capitalize() if disease_type else "N/A")
            
        st.markdown("---")
        
        # Tabs for organized details
        tab1, tab2, tab3, tab4 = st.tabs(["🌱 Crop Profile", "💊 Treatment Plan", "🛡️ Prevention", "📄 Raw JSON"])
        
        with tab1:
            if isinstance(crop_info, dict):
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"**Growth Stage:** {crop_info.get('growth_stage', 'Unknown')}")
                c2.markdown(f"**Soil Compatibility:** {crop_info.get('soil_type', 'Unknown')}")
                c3.markdown(f"**Affected Part:** {affected_part.capitalize()}")
            else:
                st.write(crop_info)
                
            st.caption(f"🔬 AI Engine: **{ai_model}**")

        with tab2:
            st.markdown('<div class="result-section-title">🩺 Recommended Treatment & Action Plan</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="treatment-box">{treatment}</div>', unsafe_allow_html=True)

        with tab3:
            st.markdown('<div class="result-section-title">🛡️ Preventive Measures</div>', unsafe_allow_html=True)
            if preventive_measures and isinstance(preventive_measures, list):
                for idx, measure in enumerate(preventive_measures, 1):
                    st.markdown(f'<div class="prevent-item"><span><b>{idx}.</b></span> <span>{measure}</span></div>', unsafe_allow_html=True)
            else:
                st.info("No specific preventive measures listed.")

        with tab4:
            st.json(payload)
            st.download_button(
                label="📥 Download JSON Report",
                data=json.dumps(payload, indent=2),
                file_name=f"crop_diagnosis_{payload.get('filename', 'report')}.json",
                mime="application/json"
            )
            
    elif uploaded_file is None:
        st.markdown("""
        <div style="border: 2px dashed #cbd5e1; border-radius: 12px; padding: 3rem 2rem; text-align: center; color: #64748b;">
            <p style="font-size: 2.5rem; margin-bottom: 0.5rem;">🍃</p>
            <h3 style="color: #475569; font-weight: 600;">No Report Generated Yet</h3>
            <p>Upload a plant leaf image on the left and click <b>Diagnose Crop Health</b> to view the diagnosis.</p>
        </div>
        """, unsafe_allow_html=True)
