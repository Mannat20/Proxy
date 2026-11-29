import streamlit as st
from calleragent import execute_pending_calls
from database import get_tasks
from tts_utils import listen_button
from ui_theme import inject_theme,status_badge,priority_badge,priority_dot,action_icon,page_header
from scheduler import resume_auto_calls,pause_auto_calls,is_auto_calls_paused
def page_calls():
    inject_theme()
    # st.title('Execute calls')
    page_header('Execute Calls', 'Run, track and review your AI-placed calls in one place.', tag='Calls', chips=['Live status', 'Auto-retry', 'Transcripts'])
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


     # feature: search/filter bar
    # col_search, col_status = st.columns([2, 1])
    # with col_search:
    #     search_name = st.text_input('Search by contact name', placeholder='e.g. ravi')
    # with col_status:
    #     status_filter = st.selectbox('Status', ['all', 'pending', 'calling', 'completed', 'failed'])
    #     tasks = get_tasks(action='call', status=status_filter, name=search_name or None)
    # tasks = get_tasks(action='call', status=status_filter, name=search_name or None)

    col_search, col_status, col_priority, col_sort = st.columns([2, 1, 1, 1])
    with col_search:
        search_name = st.text_input('Search by contact name', placeholder='e.g. ravi')
    with col_status:
        status_filter = st.selectbox('Status', ['all', 'pending', 'calling', 'completed', 'failed'])
    with col_priority:
        priority_filter = st.selectbox('Priority', ['all', 'high', 'medium', 'low'])
    with col_sort:
        sort_by = st.selectbox('Sort by', ['newest', 'priority'])

    tasks = get_tasks(action='call', status=status_filter, name=search_name or None,
                      priority=priority_filter, sort_by=sort_by)
    
    # tasks=get_tasks(action='call')
    if not tasks:
        st.write('No matching call tasks.')
        return
    # if not tasks:
    #     if st.button('Refresh'):
    #         st.rerun()
    # for task in tasks:
    #     col1, col2, col3 = st.columns([3, 2, 2])
    #     col1.write(f"{task['title']}")
    #     col2.write(f"{task['name']}")
    #     col3.markdown(status_badge(task.get('status')), unsafe_allow_html=True)
    # for task in tasks_collection.find():
    #     st.write(f"{task['title']} - {task['status']} - {task['name']}")
    # st.divider()
    
    # if st.button('Start pending Calls'):
    #     result=execute_pending_calls()

    #     for line in result:
    #         st.write(line)

    # feature: task detail expander - click a task to see full details,
    # including the transcript/summary once a call has completed
    for task in tasks:
        icon = action_icon(task.get('action'))
        label = f"{priority_dot(task.get('priority'))} {icon} {task.get('title', '')} — {task.get('name', '')}"

        with st.expander(label):
            st.markdown(status_badge(task.get('status')) + ' ' + priority_badge(task.get('priority')),
            unsafe_allow_html=True)
            st.write(f"**Description:** {task.get('description', '-')}")
            st.write(f"**Contact:** {task.get('name', '-')}")
            st.write(f"**Created:** {task.get('created_at', '-')}")

            if task.get('due_at'):
                st.write(f"**Due:** {task['due_at']}")
            if task.get('call_attempts'):
                st.write(f"**Attempts:** {task['call_attempts']}")
            if task.get('error'):
                st.write(f"**Error:** {task['error']}")

            if task.get('call_summary'):
                st.write(f"**Call Summary:** {task['call_summary']}")
                listen_button(task['call_summary'], key=f"listen_{task.get('_id')}")
            # if task.get('transcript'):
            #     st.write('**Transcript:**')
            #     for turn in task['transcript']:
            #         speaker = turn.get('role', 'unknown') if isinstance(turn, dict) else 'unknown'
            #         text = turn.get('message', '') if isinstance(turn, dict) else str(turn)
            #         st.write(f"- *{speaker}*: {text}")
            if task.get('call_duration_secs') is not None:
                st.write(f"**Duration:** {task['call_duration_secs']} sec")
            if task.get('call_transcript'):
                st.write('**Transcript:**')
                st.text(task['call_transcript'])
                listen_button(task['call_transcript'], key=f"listen_tr_{task.get('_id')}")