import streamlit as st
from calleragent import fetch_conversation_status
from ui_theme import inject_theme,metric_card_row,mode_badge
from database import get_dashboard_metrics
from aiagent import agentic_save
from scheduler import is_auto_calls_paused

def page_dashboard():
    inject_theme()
    st.title('Dashboard')
    st.markdown(mode_badge(not is_auto_calls_paused()), unsafe_allow_html=True)
    st.caption('Change this from the Execute Calls page.')
    metrics = get_dashboard_metrics()
    metric_card_row(metrics)

    if st.button('Refresh numbers'):
        st.rerun()

    st.divider()
    st.subheader('Ask Delegate AI')

    if 'dashboard_messages' not in st.session_state:
        st.session_state.dashboard_messages = []

    for message in st.session_state.dashboard_messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])
    user_input = st.chat_input('Ask a question about your calls, tasks, or contacts...')

    if user_input:
        st.session_state.dashboard_messages.append({'role': 'user', 'content': user_input})
        with st.chat_message('user'):
            st.markdown(user_input)

        input_list = [{'role': 'user', 'content': user_input}]

        with st.chat_message('assistant'):
            with st.spinner('Thinking...'):
                result = agentic_save(input_list=input_list)
            st.markdown(result)

        st.session_state.dashboard_messages.append({'role': 'assistant', 'content': result})
    # if st.button('Fetch Conversation Status'):
    #     result = fetch_conversation_status()
    
    #     for line in result:
    #         st.write(line)