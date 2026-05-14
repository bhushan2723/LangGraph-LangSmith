import streamlit as st
import sys
import os
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import extract_text_from_pdf
from graph.workflow import run_analysis, answer_question

# Import voice components
try:
    from tools.voice_tools import voice_assistant
    from tools.voice_ui import voice_settings_panel, voice_badge
    VOICE_AVAILABLE = True
except ImportError as e:
    VOICE_AVAILABLE = False
    print(f"⚠️ Voice import error: {e}")

st.set_page_config(page_title="Medical AI Agent", page_icon="🏥", layout="wide")

# CSS with Voice Styles
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: #ffffff;
    }
    
    /* Main title */
    .main-title { 
        text-align: center; 
        font-size: 2.5rem; 
        font-weight: 700; 
        color: #00897B;
        margin-bottom: 0.5rem;
    }
    
    /* Subtitle */
    .sub-title {
        text-align: center;
        color: #546E7A;
        margin-bottom: 2rem;
    }
    
    /* Chat User Message */
    .chat-user { 
        background: #1565C0; 
        border-radius: 12px 12px 4px 12px; 
        padding: 1rem; 
        margin: 0.5rem 0 0.5rem 20%; 
        color: white !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Chat AI Message */
    .chat-ai { 
        background: #4A148C; 
        border-radius: 12px 12px 12px 4px; 
        padding: 1rem; 
        margin: 0.5rem 20% 0.5rem 0; 
        color: white !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Voice badge */
    .voice-badge {
        display: inline-block;
        background: #FF416C;
        color: white;
        font-size: 10px;
        padding: 2px 8px;
        border-radius: 20px;
        margin-left: 8px;
        vertical-align: middle;
    }
    
    /* Listening animation */
    @keyframes wave {
        0% { height: 10px; }
        50% { height: 30px; }
        100% { height: 10px; }
    }
    
    .wave-bar {
        display: inline-block;
        width: 6px;
        height: 20px;
        background: white;
        margin: 0 3px;
        border-radius: 3px;
        animation: wave 0.8s infinite alternate;
    }
    
    .wave-bar:nth-child(1) { animation-delay: 0s; }
    .wave-bar:nth-child(2) { animation-delay: 0.2s; }
    .wave-bar:nth-child(3) { animation-delay: 0.4s; }
    .wave-bar:nth-child(4) { animation-delay: 0.6s; }
    .wave-bar:nth-child(5) { animation-delay: 0.8s; }
    
    /* Disabled text area */
    .stTextArea textarea:disabled { 
        color: #1a2a3a !important; 
        background-color: #f5f5f5 !important; 
        opacity: 1 !important;
        font-size: 14px !important;
    }
    
    .stTextArea textarea {
        color: #1a2a3a !important;
        background-color: #ffffff !important;
        border: 1px solid #ddd !important;
    }
    
    /* Box styles */
    .success-box { 
        background: #E8F5E9; 
        border-left: 4px solid #4CAF50; 
        padding: 1rem; 
        border-radius: 8px; 
        margin: 1rem 0;
        color: #1B5E20;
    }
    
    .info-box {
        background: #E3F2FD;
        border-left: 4px solid #2196F3;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #0D47A1;
    }
    
    .warning-box {
        background: #FFF3E0;
        border-left: 4px solid #FF9800;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #E65100;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #F5F5F5;
        border-right: 1px solid #E0E0E0;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #1a2a3a;
    }
    
    /* Headers */
    h1, h2, h3, h4 {
        color: #0D4F4F !important;
    }
    
    p, li, div {
        color: #1a2a3a;
    }
    
    /* Buttons */
    .stButton > button {
        background: #00897B;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    
    .stButton > button:hover {
        background: #00695C;
        color: white;
    }
    
    .stButton > button[kind="primary"] {
        background: #00897B;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: #F5F5F5;
        color: #0D4F4F;
        font-weight: 600;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: #F5F5F5;
        padding: 0.5rem;
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #0D4F4F;
        font-weight: 500;
        background: white;
        border-radius: 6px;
    }
    
    .stTabs [aria-selected="true"] {
        background: #00897B !important;
        color: white !important;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: #FAFFFE;
        border: 2px dashed #B2DFDB;
        border-radius: 12px;
    }
    
    .stSpinner > div {
        border-top-color: #00897B !important;
    }
    
    hr {
        border-color: #E0E0E0;
    }
    
    /* Voice button special */
    div[data-testid="column"] .stButton > button:has(> div:contains("🎤")) {
        background: linear-gradient(135deg, #FF416C, #FF4B2B);
    }
</style>
""", unsafe_allow_html=True)

# Session state
if "report_text" not in st.session_state:
    st.session_state.report_text = ""
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "summary" not in st.session_state:
    st.session_state.summary = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = VOICE_AVAILABLE

# Sidebar
with st.sidebar:
    st.markdown("## 🏥 Medical AI Agent")
    st.markdown("---")
    
    # Voice Settings Panel
    if VOICE_AVAILABLE:
        voice_settings = voice_settings_panel()
        st.session_state.voice_enabled = voice_settings.get("enabled", False)
        st.session_state.voice_speed = voice_settings.get("speed", 170)
        st.session_state.voice_volume = voice_settings.get("volume", 0.9)
    else:
        st.error("❌ Voice not available")
        st.code("pip install speechrecognition pyttsx3 pyaudio", language="bash")
    
    st.markdown("---")
    
    st.markdown("### 📋 How to Use")
    st.markdown("""
    <div style='background: white; padding: 12px; border-radius: 8px;'>
    <b>📝 Text Mode:</b><br>
    1️⃣ Upload PDF or paste text<br>
    2️⃣ Click <b>Analyze</b><br>
    3️⃣ Type questions below<br><br>
    <b>🎤 Voice Mode:</b><br>
    1️⃣ Enable voice above<br>
    2️⃣ Click <b>Ask by Voice</b><br>
    3️⃣ Speak your question<br>
    4️⃣ Listen to AI response
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # API Status
    from utils.config import config
    if config.groq_api_key:
        st.success("✅ Groq API Connected")
    else:
        st.error("❌ Groq API Missing")
    
    st.markdown("---")
    
    # Clear buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    with col2:
        if st.button("🔄 Clear All", use_container_width=True):
            st.session_state.report_text = ""
            st.session_state.analysis = None
            st.session_state.summary = None
            st.session_state.chat_history = []
            st.rerun()

# Main content
st.markdown('<h1 class="main-title">🏥 Medical AI Agent</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Powered by LangGraph & Groq | 🎤 Voice Enabled</p>', unsafe_allow_html=True)

# Disclaimer
st.markdown("""
<div class="warning-box">
⚠️ <strong>Disclaimer:</strong> This tool is for informational purposes only. 
Always consult a qualified healthcare professional for medical advice.
</div>
""", unsafe_allow_html=True)

# Input tabs
tab1, tab2 = st.tabs(["📎 Upload PDF", "📝 Paste Text"])

with tab1:
    st.markdown("### Upload PDF Report")
    uploaded = st.file_uploader("Choose a PDF file", type=["pdf"], label_visibility="collapsed")
    if uploaded:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.info(f"📄 File: {uploaded.name}")
        with col2:
            if st.button("📤 Extract Text", use_container_width=True):
                with st.spinner("Extracting text from PDF..."):
                    try:
                        text = extract_text_from_pdf(uploaded.read())
                        st.session_state.report_text = text
                        st.success(f"✅ Text extracted! ({len(text):,} characters)")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

with tab2:
    st.markdown("### Paste Medical Report")
    sample_text = """Patient: Rahul Sharma, 28 years, Male

Blood Test Results:
- Hemoglobin: 9.5 g/dL (Normal: 13-17) → LOW
- Vitamin D: Low (Normal: Normal)
- Blood Sugar: 95 mg/dL (Normal: 70-110) → NORMAL
- WBC Count: 14000 /µL (Normal: 4000-11000) → HIGH
- Platelets: 250000 /µL (Normal: 150000-450000) → NORMAL

Doctor Notes: Patient shows mild anemia and vitamin D deficiency. 
Elevated WBC may indicate infection. Follow-up recommended."""
    
    use_sample = st.checkbox("Use sample report")
    text_input = st.text_area(
        "Report text",
        value=sample_text if use_sample else "",
        height=250,
        placeholder="Paste your medical report text here...",
        label_visibility="collapsed"
    )
    
    if st.button("📝 Use This Text", use_container_width=True):
        if text_input.strip():
            st.session_state.report_text = text_input
            st.success("✅ Report text saved!")
        else:
            st.warning("⚠️ Please paste some text first.")

# Show report preview
if st.session_state.report_text:
    with st.expander("📄 View Extracted Report Text", expanded=False):
        st.text_area(
            "Report Content",
            value=st.session_state.report_text,
            height=200,
            disabled=True,
            label_visibility="collapsed"
        )
        st.caption(f"Total characters: {len(st.session_state.report_text):,}")
    
    # Analyze button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔍 Analyze with LangGraph", type="primary", use_container_width=True):
            with st.spinner("🧠 AI is analyzing your report..."):
                start = time.time()
                try:
                    result = run_analysis(st.session_state.report_text)
                    duration = time.time() - start
                    
                    st.session_state.analysis = result.get("analysis")
                    st.session_state.summary = result.get("summary")
                    
                    st.success(f"✅ Analysis complete in {duration:.2f} seconds!")
                    
                    # Voice welcome after analysis
                    if st.session_state.voice_enabled and VOICE_AVAILABLE:
                        try:
                            voice_assistant.speak_offline("Analysis complete. You can now ask questions about your report.")
                        except:
                            pass
                except Exception as e:
                    st.error(f"❌ Analysis failed: {str(e)}")
    
    # Show results
    if st.session_state.analysis:
        st.markdown("---")
        st.markdown("## 📊 AI Analysis Results")
        
        st.markdown(f"""
        <div style='background: #F5F5F5; padding: 1.5rem; border-radius: 12px; margin: 1rem 0;'>
        {st.session_state.analysis}
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.summary:
            st.info(f"📝 **Quick Summary:** {st.session_state.summary}")
        
        # Q&A Section with Voice
        st.markdown("---")
        st.markdown("## 💬 Ask Questions About Your Report")
        
        # Voice Input Button
        if st.session_state.voice_enabled and VOICE_AVAILABLE:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                voice_clicked = st.button("🎤 Ask by Voice", use_container_width=True, type="primary")
                
                if voice_clicked:
                    with st.spinner("🎤 Listening... Please speak clearly"):
                        try:
                            # Show listening animation
                            listening_placeholder = st.empty()
                            with listening_placeholder.container():
                                st.markdown("""
                                <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #FF416C, #FF4B2B); border-radius: 20px; margin: 10px 0;'>
                                    <div class="wave-bar"></div>
                                    <div class="wave-bar"></div>
                                    <div class="wave-bar"></div>
                                    <div class="wave-bar"></div>
                                    <div class="wave-bar"></div>
                                    <p style="color: white; margin-top: 15px;">🎤 Listening... Please speak clearly</p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            question = voice_assistant.listen_offline(timeout=5, phrase_time_limit=10)
                            listening_placeholder.empty()
                            
                            if question:
                                st.success(f"🎤 You asked: {question}")
                                
                                with st.spinner("🤔 Finding answer..."):
                                    answer = answer_question(
                                        st.session_state.report_text,
                                        question,
                                        st.session_state.chat_history
                                    )
                                    
                                    st.session_state.chat_history.append({
                                        "question": question,
                                        "answer": answer,
                                        "is_voice": True
                                    })
                                    
                                    # Speak the answer
                                    voice_assistant.speak_with_variation(
                                        answer, 
                                        st.session_state.get('voice_speed', 170),
                                        st.session_state.get('voice_volume', 0.9)
                                    )
                                    st.rerun()
                            else:
                                st.warning("Could not understand. Please try again or type below.")
                        except Exception as e:
                            st.error(f"Voice error: {str(e)}")
            
            st.markdown("<p style='text-align: center; color: #666;'>⬇️ Or type your question below ⬇️</p>", unsafe_allow_html=True)
        else:
            if VOICE_AVAILABLE:
                st.info("🔇 Voice is disabled. Enable it in the sidebar to use voice input.")
        
        # Chat history display
        if st.session_state.chat_history:
            for idx, chat in enumerate(st.session_state.chat_history):
                # Question with voice badge if applicable
                if chat.get('is_voice', False):
                    st.markdown(f"""
                    <div class="chat-user">
                    🧑 <strong>You:</strong> {chat['question']} <span class="voice-badge">🎤 Voice</span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-user">
                    🧑 <strong>You:</strong> {chat['question']}
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class="chat-ai">
                🤖 <strong>AI:</strong> {chat['answer']}
                </div>
                """, unsafe_allow_html=True)
                
                # Replay button for voice answers
                if chat.get('is_voice', False) and st.session_state.voice_enabled and VOICE_AVAILABLE:
                    if st.button(f"🔊 Replay Answer", key=f"replay_{idx}"):
                        try:
                            voice_assistant.speak_with_variation(
                                chat['answer'],
                                st.session_state.get('voice_speed', 170),
                                st.session_state.get('voice_volume', 0.9)
                            )
                        except:
                            pass
        
        # Text input (always available)
        st.markdown("### ✍️ Type Your Question")
        col1, col2 = st.columns([4, 1])
        with col1:
            question = st.text_input(
                "Ask a question",
                placeholder="e.g., What do my blood test results mean? Is there any concern?",
                label_visibility="collapsed"
            )
        with col2:
            ask_button = st.button("Send 📝", use_container_width=True)
        
        if ask_button and question:
            with st.spinner("🤔 Finding answer..."):
                try:
                    answer = answer_question(
                        st.session_state.report_text,
                        question,
                        st.session_state.chat_history
                    )
                    st.session_state.chat_history.append({
                        "question": question,
                        "answer": answer,
                        "is_voice": False
                    })
                    
                    # Speak if voice enabled
                    if st.session_state.voice_enabled and VOICE_AVAILABLE:
                        try:
                            voice_assistant.speak_with_variation(
                                answer,
                                st.session_state.get('voice_speed', 170),
                                st.session_state.get('voice_volume', 0.9)
                            )
                        except:
                            pass
                    
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        # Suggested questions
        if not st.session_state.chat_history:
            st.markdown("### 💡 Suggested Questions")
            cols = st.columns(2)
            suggestions = [
                "What are the abnormal findings?",
                "What should I ask my doctor?",
                "Are there any urgent concerns?",
                "What lifestyle changes are recommended?"
            ]
            for i, sugg in enumerate(suggestions):
                button_col = cols[i % 2]
                if button_col.button(f"💬 {sugg}", use_container_width=True):
                    with st.spinner("🤔 Finding answer..."):
                        try:
                            answer = answer_question(
                                st.session_state.report_text,
                                sugg,
                                st.session_state.chat_history
                            )
                            st.session_state.chat_history.append({
                                "question": sugg,
                                "answer": answer,
                                "is_voice": False
                            })
                            
                            if st.session_state.voice_enabled and VOICE_AVAILABLE:
                                try:
                                    voice_assistant.speak_with_variation(
                                        answer,
                                        st.session_state.get('voice_speed', 170),
                                        st.session_state.get('voice_volume', 0.9)
                                    )
                                except:
                                    pass
                            
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")

else:
    # Empty state
    st.markdown("""
    <div class="info-box">
    👆 <strong>Get Started:</strong><br>
    1️⃣ Upload a PDF report or paste text above<br>
    2️⃣ Click <strong>Analyze</strong><br>
    3️⃣ Enable voice in sidebar for voice input<br>
    4️⃣ Ask questions by typing or speaking!
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.8rem; padding: 1rem;'>
🎤 <strong>Voice Enabled - 100% Open Source</strong> | 🔒 Your data is processed locally | Medical AI Agent v3.0
</div>
""", unsafe_allow_html=True)