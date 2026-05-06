# AR Reconciliation Workflow Engine

##  Overview
This project implements an asynchronous workflow engine for Accounts Receivable (AR) reconciliation using ERP data.

The system processes records through modular stages and is designed with a strong focus on:
- Workflow orchestration
- State management
- Retry mechanisms
- Fault tolerance

##  Features

- Modular workflow stages:
- Ingestion
- Matching
- Validation
- Decision Routing
-  Retry support for failed stages  
-  Resume from last successful stage (no restart from scratch)  
-  Asynchronous execution using Celery  
-  Idempotent workflow handling (safe for duplicate submissions)  
-  State persistence using SQLite  
-  Logging and monitoring support  


## Architecture

Trigger (script) 
    ↓
Celery Worker 
    ↓ 
Workflow Engine (Stages) 
    ↓ 
SQLite (State) 
    ↓ 
Output (CSV)


## Workflow Stages

1. Ingestion
   - Reads ERP dataset (CSV)
   - Loads data into memory

2. Matching
   - Recomputes expected balance using ERP formula

3. Validation
   - Compares expected vs actual balance
   - Flags mismatches

4. Decision Routing
   - Saves mismatched records to output file



##  Tech Stack

- Python
- Celery (asynchronous task processing)
- Redis (message broker)
- SQLite (state persistence)
- Pandas / NumPy (data processing)


##  Setup Instructions

### 1. Clone / Extract Project

pip install -r requirements.txt
celery -A tasks worker --loglevel=info --pool=solo
python run.py

Output
mismatches.csv → contains reconciliation mismatches
workflow.db → stores workflow state
