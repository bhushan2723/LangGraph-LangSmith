"""Voice UI Components for Streamlit."""

import streamlit as st
import time
from typing import Optional


def voice_button_animated():
    """Create an animated voice button."""
    
    button_html = """
    <style>
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 65, 108, 0.7); }
        70% { transform: scale(1.05); box-shadow: 0 0 0 20px rgba(255, 65, 108, 0); }
        100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 65, 108, 0); }
    }
    
    .voice-pulse {
        animation: pulse 2s infinite;
        background: linear-gradient(135deg, #FF416C, #FF4B2B);
        border: none;
        border-radius: 50px;
        padding: 15px 30px;
        font-size: 18px;
        font-weight: bold;
        color: white;
        cursor: pointer;
        width: 100%;
        transition: all 0.3s ease;
    }
    
    .voice-pulse:hover {
        transform: scale(1.05);
    }
    </style>
    
    <button class="voice-pulse" onclick="alert('Voice recording started...')">
        🎤 Click and Speak
    </button>
    """
    
    return st.markdown(button_html, unsafe_allow_html=True)


def listening_animation():
    """Show listening animation."""
    
    animation_html = """
    <style>
    @keyframes wave {
        0% { height: 10px; }
        50% { height: 30px; }
        100% { height: 10px; }
    }
    
    .wave-container {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 20px;
        margin: 10px 0;
    }
    
    .wave-bar {
        display: inline-block;
        width: 5px;
        height: 20px;
        background: white;
        margin: 0 3px;
        border-radius: 3px;
        animation: wave 0.5s infinite alternate;
    }
    
    .wave-bar:nth-child(1) { animation-delay: 0s; }
    .wave-bar:nth-child(2) { animation-delay: 0.1s; }
    .wave-bar:nth-child(3) { animation-delay: 0.2s; }
    .wave-bar:nth-child(4) { animation-delay: 0.3s; }
    .wave-bar:nth-child(5) { animation-delay: 0.4s; }
    </style>
    
    <div class="wave-container">
        <div class="wave-bar"></div>
        <div class="wave-bar"></div>
        <div class="wave-bar"></div>
        <div class="wave-bar"></div>
        <div class="wave-bar"></div>
        <p style="color: white; margin-top: 10px;">🎤 Listening... Please speak clearly</p>
    </div>
    """
    
    return st.markdown(animation_html, unsafe_allow_html=True)


def voice_badge():
    """Show voice badge for voice messages."""
    
    badge_html = """
    <span style="
        display: inline-block;
        background: #FF416C;
        color: white;
        font-size: 10px;
        padding: 2px 8px;
        border-radius: 20px;
        margin-left: 8px;
    ">
        🎤 Voice
    </span>
    """
    
    return badge_html


def voice_settings_panel():
    """Voice settings panel for sidebar."""
    
    st.markdown("### 🎙️ Voice Settings")
    
    voice_enabled = st.toggle("Enable Voice", value=True)
    
    if voice_enabled:
        st.success("✅ Voice mode active")
        
        # Speed control
        speed = st.slider("Speaking Speed", 100, 250, 170)
        
        # Volume control
        volume = st.slider("Volume", 0.0, 1.0, 0.9)
        
        # Test button
        if st.button("🔊 Test Voice"):
            from tools.voice_tools import voice_assistant
            voice_assistant.speak_offline("Hello! Voice is working perfectly!")
        
        return {"enabled": True, "speed": speed, "volume": volume}
    else:
        st.info("🔇 Voice mode disabled")
        return {"enabled": False, "speed": 170, "volume": 0.9}









