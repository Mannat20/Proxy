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
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    # user_input = st.chat_input('Type Your Task here')
    typed_task = st.chat_input('Type Your Task here')
    audio = st.audio_input('Or speak your task')

    user_input = typed_task
    if not user_input and audio is not None:
        audio_id = hashlib.md5(audio.getvalue()).hexdigest()
        if st.session_state.get('last_audio_id') != audio_id:
            st.session_state['last_audio_id'] = audio_id
            with st.spinner('Listening...'):
                user_input = transcribe_audio(openai_client, audio, LLM_MODEL)
            st.info(f'Heard: {user_input}')


    if user_input:

        message = {
            'role': 'user',
            'content': user_input
        }

        st.session_state.messages.append(message)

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