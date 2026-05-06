from tasks import run_workflow_task

if __name__ == "__main__":
    file_path = "./data/erp_export.csv"
    workflow_id = "WF8"
    run_workflow_task.delay(file_path,workflow_id)