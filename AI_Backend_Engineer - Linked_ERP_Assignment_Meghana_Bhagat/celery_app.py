import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

REDIS_URL=os.getenv("REDIS_URL")

if not REDIS_URL:
    raise ValueError("Redis_URL not set in environment variables")

app=Celery("workflow",broker=REDIS_URL,
           backend=REDIS_URL)

app.conf.task_routes = {
    "tasks.run_workflow_task":{"queue":"workflow_queue"}
}