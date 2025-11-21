# 🚀 Setup Rápido - Airflow

## Instalación en 5 pasos

### 1. Crear ambiente virtual
```bash
cd archived_airflow
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar Airflow
```bash
export AIRFLOW_HOME=$(pwd)/airflow_home
airflow db init
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin
```

### 4. Configurar rutas en el DAG
Edita `dags/dbt_pipeline_dag.py` y ajusta las rutas si es necesario:
- `PROJECT_ROOT`: Ruta al proyecto principal
- `DBT_PROJECT_DIR`: Ruta al proyecto dbt
- `DBT_PROFILES_DIR`: Ruta a profiles.yml

### 5. Iniciar Airflow
```bash
# Terminal 1: Webserver
airflow webserver --port 8080

# Terminal 2: Scheduler
airflow scheduler
```

### 6. Acceder a la UI
Abre: http://localhost:8080
- Usuario: `admin`
- Contraseña: `admin`

## Ejecutar DAG
1. En la UI, busca `dbt_churn_prediction_pipeline`
2. Activa el DAG (toggle switch)
3. Haz clic en "Trigger DAG" para ejecutar manualmente

## Troubleshooting

**Error: "DAG not found"**
- Verifica que `AIRFLOW_HOME` esté configurado
- Verifica que `dags_folder` en `airflow.cfg` apunte a `dags/`

**Error: "dbt command not found"**
- Asegúrate de tener dbt instalado: `pip install dbt-core dbt-duckdb`
- Verifica que el venv esté activado

