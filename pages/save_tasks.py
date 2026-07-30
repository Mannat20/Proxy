import streamlit as st
import time
from aiagent import agentic_save
from ui_theme import inject_theme
def page_tasks():
    inject_theme()
    st.subheader('Write a Task to Delegate')
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # List all the previous messages stored in list
    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    user_input = st.chat_input('Type Your Task here')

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