import streamlit as st
import requests
from PIL import Image
import io
import os

# ---------- DYNAMIC API URL (Render Ke Liye) ----------
DEFAULT_API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
# ----------------------------------------------------

st.set_page_config(page_title="AI Scam Checker", page_icon="🛡️", layout="wide")

st.title("🛡️ AI Scam & Notice Checker")
st.markdown("*Pakistan mein fake messages, challans, aur bank scams se bachao!*")

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.write("""
    Ye app AI use karta hai detect karne ke liye ke message:
    - ✅ Safe hai
    - ⚠️ Scam hai
    - 🔴 Fraud hai
    
    **Features:**
    - Text analysis
    - Screenshot OCR
    - Urdu support
    - Real-time detection
    """)
    
    st.header("🔗 API Status")
    
    # API URL input with default from environment
    api_url = st.text_input("API URL", value=DEFAULT_API_URL)
    
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            st.success("✅ API Connected")
        else:
            st.warning("⚠️ API Issue")
    except:
        st.error("❌ API Not Connected (Start backend first)")

# Main tabs
tab1, tab2 = st.tabs(["📝 Text Message", "🖼️ Screenshot"])

# ================ TAB 1: TEXT MESSAGE ================
with tab1:
    st.subheader("Paste the suspicious message here")
    
    text_input = st.text_area(
        "Message text",
        placeholder="Example: 'Congratulations! You won 500,000 PKR. Click here to claim...'",
        height=150
    )
    
    if st.button("🔍 Detect Now", type="primary"):
        if text_input:
            with st.spinner("Analyzing message..."):
                try:
                    response = requests.post(
                        f"{api_url}/detect/text",
                        json={"text": text_input},
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        verdict = result.get("verdict", "UNKNOWN")
                        confidence = result.get("confidence", 0)
                        red_flags = result.get("red_flags", [])
                        advice = result.get("advice", "")
                        reasoning = result.get("reasoning", "")
                        
                        if verdict == "SCAM":
                            st.error(f"🚨 **SCAM DETECTED!**")
                            st.progress(confidence / 100)
                            st.write(f"**Confidence:** {confidence}%")
                            if red_flags:
                                st.write("**🔴 Red Flags Found:**")
                                for flag in red_flags:
                                    st.write(f"⚠️ {flag}")
                            st.warning(f"💡 **Advice:** {advice}")
                            st.info(f"📝 **Reasoning:** {reasoning}")
                        elif verdict == "SAFE":
                            st.success(f"✅ **Message appears SAFE**")
                            st.progress(confidence / 100)
                            st.write(f"**Confidence:** {confidence}%")
                            st.info(f"💡 {advice}")
                        else:
                            st.warning(f"⚠️ Unknown verdict")
                            st.json(result)
                    else:
                        st.error(f"Error: {response.status_code}")
                except Exception as e:
                    st.error(f"Connection Error: {str(e)}")
                    st.info("Make sure backend is running: `uvicorn app.main:app --reload --port 8000`")
        else:
            st.warning("Please enter some text to analyze.")

# ================ TAB 2: SCREENSHOT ================
with tab2:
    st.subheader("Upload screenshot of suspicious message")
    
    uploaded_file = st.file_uploader(
        "Choose an image",
        type=['png', 'jpg', 'jpeg', 'webp'],
        help="Screenshot of WhatsApp, SMS, email, or any message"
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        # FIX: use_container_width (newer Streamlit version)
        st.image(image, caption="Uploaded Screenshot", use_container_width=True)
        
        if st.button("🔍 Analyze Screenshot", type="primary"):
            with st.spinner("Extracting text and analyzing..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(
                        f"{api_url}/detect/image",
                        files=files,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.success("✅ Text extracted! Here's the analysis:")
                        verdict = result.get("verdict", "UNKNOWN")
                        confidence = result.get("confidence", 0)
                        red_flags = result.get("red_flags", [])
                        advice = result.get("advice", "")
                        
                        if verdict == "SCAM":
                            st.error(f"🚨 **SCAM DETECTED!**")
                            st.progress(confidence / 100)
                            st.write(f"**Confidence:** {confidence}%")
                            if red_flags:
                                st.write("**🔴 Red Flags Found:**")
                                for flag in red_flags:
                                    st.write(f"⚠️ {flag}")
                            st.warning(f"💡 **Advice:** {advice}")
                        elif verdict == "SAFE":
                            st.success(f"✅ **Message appears SAFE**")
                            st.progress(confidence / 100)
                            st.write(f"**Confidence:** {confidence}%")
                            st.info(f"💡 {advice}")
                        else:
                            st.warning(f"⚠️ Unknown verdict")
                            st.json(result)
                    else:
                        st.error(f"Error: {response.status_code}")
                except Exception as e:
                    st.error(f"Connection Error: {str(e)}")