import io
import streamlit as st
from gtts import gTTS


@st.cache_data(show_spinner=False)
def text_to_speech(text, lang="en"):
    buf = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buf)
    return buf.getvalue()


def listen_button(text, key, lang="en"):
    if not text:
        return
    if st.button("🔊 Listen", key=key):
        with st.spinner("Preparing audio..."):
            audio_bytes = text_to_speech(text, lang)
        st.audio(audio_bytes, format="audio/mp3")