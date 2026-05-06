from celery_app import app
from workflow_final import run_workflow

@app.task(bind=True,autoretry_for=(Exception,),retry_backoff=2,retry_kwargs={"max_retries":3})
def run_workflow_task(self,file_path,workflow_id):
    run_workflow(file_path,workflow_id)