import atexit
from apscheduler.schedulers.background import BackgroundScheduler
from calleragent import execute_pending_calls, fetch_conversation_status


_scheduler = None

def start_scheduler():
     # this is what makes calls run automatically without a button click
    global _scheduler

    if _scheduler is not None:
        return _scheduler

    _scheduler=BackgroundScheduler(daemon=True)  # Creating a scheduler object
    _scheduler.add_job(
        execute_pending_calls,'interval',seconds=30,
        id="execute_pending_calls",max_instances=1,coalesce=True
    )
    _scheduler.add_job(
        fetch_conversation_status, 'interval', seconds=20,
        id='fetch_conversation_status', max_instances=1, coalesce=True,
        replace_existing=True
        
    )
    _scheduler.start()

    # default to manual mode - calling still gets checked/updated automatically
    # via fetch_conversation_status, but new calls only go out once the user
    # switches auto-execute on from the Execute Calls page
    _scheduler.pause_job('execute_pending_calls')
    atexit.register(lambda: _scheduler.shutdown(wait=False))
    print('[Scheduler] Background scheduler started - calls will run automatically.')
    return _scheduler

# lets pages/execute_calls.py switch between automatic and manual call execution
def pause_auto_calls():
    if _scheduler is not None:
        _scheduler.pause_job('execute_pending_calls')


def resume_auto_calls():
    if _scheduler is not None:
        _scheduler.resume_job('execute_pending_calls')


def is_auto_calls_paused():
    if _scheduler is None:
        return False
    job = _scheduler.get_job('execute_pending_calls')
    return job.next_run_time is None if job else False