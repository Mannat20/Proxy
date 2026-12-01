import streamlit as st
import time
from aiagent import agentic_save
from ui_theme import inject_theme
import base64
import hashlib
from config import openai_client,LLM_MODEL
def transcribe_audio(client, audio_file, model):
    b64 = base64.b64encode(audio_file.getvalue()).decode("utf-8")
    response = client.chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "Transcribe this audio exactly. Return only the spoken words, nothing else."},
                {"type": "input_audio", "input_audio": {"data": b64, "format": "wav"}},
            ],
        }],
    )
    return response.choices[0].message.content.strip()
def page_tasks():
    inject_theme()
    st.subheader('Write a Task to Delegate')
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # List all the previous messages stored in list
    for message in st.session_state.messages:
        if message.get('heard'):
            st.info(f"Heard: {message['content']}")
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    # user_input = st.chat_input('Type Your Task here')
    typed_task = st.chat_input('Type Your Task here')
    user_input = typed_task
    from_voice = False
    if not user_input and st.session_state.get('pending_voice_task'):
        user_input = st.session_state.pop('pending_voice_task')
        from_voice = True
        # st.info(f'Heard: {user_input}')


    if user_input:

        message = {
            'role': 'user',
            'content': user_input,
            'heard': from_voice
        }

        st.session_state.messages.append(message)
        if from_voice:
            st.info(f'Heard: {user_input}')
        with st.chat_message(message['role']):
            st.markdown(message['content'])

        input_list = [
            {"role": "user", "content": user_input}
        ]
        with st.spinner('Thinking...'):
            result=agentic_save(input_list=input_list)
        message = {
            'role': 'assistant',
            'content': result
            }

        st.session_state.messages.append(message)

        with st.chat_message(message['role']):
            typing_placeholder = st.empty()
            typing_text = ''
            for character in message['content']:
                typing_text += character
                typing_placeholder.markdown(typing_text)
                time.sleep(0.01)

    if 'audio_key' not in st.session_state:
        st.session_state['audio_key'] = 0

    audio = st.audio_input('Or speak your next task', key=f"audio_{st.session_state['audio_key']}")

    if audio is not None:
        with st.spinner('Listening...'):
            st.session_state['pending_voice_task'] = transcribe_audio(openai_client, audio, LLM_MODEL)
        st.session_state['audio_key'] += 1
        st.rerun()