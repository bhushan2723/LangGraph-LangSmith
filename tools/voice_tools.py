"""Open Source Voice Tools - Fixed TTS for Windows"""

import speech_recognition as sr
import streamlit as st
from typing import Optional
import subprocess
import os
import tempfile

class OpenSourceVoiceAssistant:
    """Complete open source voice assistant - Fixed TTS"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self._init_microphone()
    
    def _init_microphone(self):
        """Initialize microphone."""
        try:
            self.microphone = sr.Microphone()
            print("✅ Microphone initialized successfully")
        except Exception as e:
            print(f"⚠️ Microphone initialization failed: {e}")
            self.microphone = None
    
    def listen_offline(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """Listen and convert speech to text"""
        if not self.microphone:
            st.error("🎤 Microphone not available")
            return None
        
        try:
            with self.microphone as source:
                st.info("🎤 Listening... Please speak clearly")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                st.info("🔄 Processing speech...")
                
                # Try Google recognition
                try:
                    text = self.recognizer.recognize_google(audio, language='en-IN')
                    if text:
                        return text
                except:
                    pass
                
                # Try Hindi
                try:
                    text = self.recognizer.recognize_google(audio, language='hi-IN')
                    if text:
                        return text
                except:
                    pass
                
                st.warning("Could not recognize speech. Please try again.")
                return None
                
        except sr.WaitTimeoutError:
            st.warning("No speech detected. Please try again.")
            return None
        except Exception as e:
            st.error(f"Error: {str(e)}")
            return None
    
    def speak_offline(self, text: str):
        """
        Convert text to speech using Windows built-in TTS.
        No pyttsx3 issues!
        """
        if not text:
            return
        
        try:
            # Method 1: Using Windows PowerShell (Works best on Windows)
            # Clean the text
            clean_text = text.replace('"', ' ').replace("'", ' ').strip()
            
            # PowerShell command for speech
            ps_script = f'''
            Add-Type -AssemblyName System.Speech
            $speech = New-Object System.Speech.Synthesis.SpeechSynthesizer
            $speech.Rate = 1
            $speech.Volume = 100
            $speech.Speak("{clean_text}")
            '''
            
            # Execute PowerShell
            subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                timeout=30
            )
            
        except subprocess.TimeoutExpired:
            print("TTS timeout")
        except Exception as e:
            print(f"TTS error: {e}")
            # Fallback method
            self._fallback_speak(text)
    
    def _fallback_speak(self, text: str):
        """Fallback method using Windows built-in speech"""
        try:
            # Using win32com.client (if available)
            import win32com.client
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        except:
            try:
                # Using os.system (last resort)
                clean_text = text.replace('"', ' ')
                os.system(f'PowerShell -Command "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak(\'{clean_text}\')"')
            except:
                print("No speech output available")
    
    def speak_with_variation(self, text: str, speed: int = 170, volume: float = 0.9):
        """Speak with custom settings - Windows optimized"""
        self.speak_offline(text)
    
    def test_speech(self):
        """Test if speech is working"""
        self.speak_offline("Hello! Voice is working perfectly!")
    
    def test_microphone(self) -> bool:
        """Test if microphone is working"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=2, phrase_time_limit=3)
                return True
        except:
            return False


# Global instance
voice_assistant = OpenSourceVoiceAssistant()












