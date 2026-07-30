import streamlit as st
from calleragent import execute_pending_calls
from database import get_tasks
from ui_theme import inject_theme,status_badge
from scheduler import resume_auto_calls,pause_auto_calls,is_auto_calls_paused
def page_calls():
    inject_theme()
    st.title('Execute calls')
    auto_mode = st.toggle('Auto-execute calls in background', value=not is_auto_calls_paused())

    if auto_mode:
        resume_auto_calls()
        st.caption('Calls run automatically every 30 seconds - no action needed.')
    else:
        pause_auto_calls()
        st.caption('Automatic execution paused. Use the button below to run pending calls manually.')

        if st.button('Run Pending Calls Now'):
            with st.spinner('Placing calls...'):
                result = execute_pending_calls()
            for line in result:
                st.write(line)
    # st.caption('Calls run automatically in the background - a scheduler dials pending call-tasks and updates their status here.')

    if st.button('Refresh'):
        st.rerun()
    st.subheader('Task Board')
    tasks=get_tasks(action='call')
    if not tasks:
        if st.button('Refresh'):
            st.rerun()
    for task in tasks:
        col1, col2, col3 = st.columns([3, 2, 2])
        col1.write(f"{task['title']}")
        col2.write(f"{task['name']}")
        col3.markdown(status_badge(task.get('status')), unsafe_allow_html=True)
    # for task in tasks_collection.find():
    #     st.write(f"{task['title']} - {task['status']} - {task['name']}")
    # st.divider()
    
    # if st.button('Start pending Calls'):
    #     result=execute_pending_calls()

    #     for line in result:
    #         st.write(line)