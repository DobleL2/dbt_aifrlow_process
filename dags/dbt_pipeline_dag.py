"""
DAG para automatizar el pipeline completo de dbt para Churn Prediction
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
import os
from pathlib import Path

# Configuración del proyecto
PROJECT_ROOT = Path(__file__).parent.parent.parent
DBT_PROJECT_DIR = PROJECT_ROOT
DBT_PROFILES_DIR = PROJECT_ROOT
DB_PATH = PROJECT_ROOT / "churn_prediction.duckdb"

# Argumentos por defecto del DAG
default_args = {
    'owner': 'data_engineering',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Definición del DAG
dag = DAG(
    'dbt_churn_prediction_pipeline',
    default_args=default_args,
    description='Pipeline completo de dbt para Churn Prediction',
    schedule='@daily',  # Ejecutar diariamente
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['dbt', 'churn_prediction', 'data_warehouse'],
)

# Task 1: Generar datos de prueba
generate_data = BashOperator(
    task_id='generate_data',
    bash_command=f'cd {PROJECT_ROOT} && python generate_data.py',
    dag=dag,
)

# Task 2: Instalar dependencias de dbt
dbt_deps = BashOperator(
    task_id='dbt_deps',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt deps --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 3: Compilar modelos dbt
dbt_compile = BashOperator(
    task_id='dbt_compile',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt compile --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 4: Ejecutar modelos staging
dbt_run_staging = BashOperator(
    task_id='dbt_run_staging',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt run --select staging --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 5: Ejecutar modelos intermediate
dbt_run_intermediate = BashOperator(
    task_id='dbt_run_intermediate',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt run --select intermediate --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 6: Ejecutar modelos marts
dbt_run_marts = BashOperator(
    task_id='dbt_run_marts',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt run --select marts --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 7: Ejecutar snapshots
dbt_snapshot = BashOperator(
    task_id='dbt_snapshot',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt snapshot --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 8: Ejecutar tests
dbt_test = BashOperator(
    task_id='dbt_test',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt test --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Task 9: Generar documentación
dbt_docs_generate = BashOperator(
    task_id='dbt_docs_generate',
    bash_command=f'cd {DBT_PROJECT_DIR} && dbt docs generate --profiles-dir {DBT_PROFILES_DIR}',
    dag=dag,
)

# Definir dependencias entre tareas
generate_data >> dbt_deps >> dbt_compile
dbt_compile >> dbt_run_staging >> dbt_run_intermediate >> dbt_run_marts
dbt_run_marts >> dbt_snapshot
dbt_run_marts >> dbt_test
dbt_snapshot >> dbt_docs_generate
dbt_test >> dbt_docs_generate

