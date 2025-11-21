# 🚀 Airflow Orchestration para Churn Prediction Pipeline

Este directorio contiene la configuración y DAGs de Apache Airflow para automatizar el pipeline completo de dbt del proyecto de Churn Prediction.

## 📋 Descripción

Este módulo de Airflow automatiza:
- Generación de datos de prueba
- Instalación de dependencias dbt
- Compilación de modelos
- Ejecución de modelos por capas (staging → intermediate → marts)
- Ejecución de snapshots
- Tests de calidad de datos
- Generación de documentación

## 🏗️ Estructura

```
archived_airflow/
├── dags/
│   ├── __init__.py
│   └── dbt_pipeline_dag.py    # DAG principal del pipeline
├── requirements.txt            # Dependencias Python
├── airflow.cfg.example         # Configuración de Airflow (ejemplo)
├── .env.example                # Variables de entorno (ejemplo)
└── README.md                   # Este archivo
```

## 🚀 Instalación y Configuración

### 1. Crear ambiente virtual

```bash
cd archived_airflow
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Airflow

```bash
# Establecer AIRFLOW_HOME (ajustar según tu sistema)
export AIRFLOW_HOME=$(pwd)/airflow_home

# Inicializar base de datos de Airflow
airflow db init

# Crear usuario administrador
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin
```

### 4. Configurar variables de entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con tus rutas específicas
```

### 5. Configurar airflow.cfg (opcional)

```bash
# Copiar archivo de ejemplo
cp airflow.cfg.example airflow.cfg

# Editar con tus configuraciones
```

## 🎯 Uso

### Iniciar webserver

```bash
# En una terminal
airflow webserver --port 8080
```

### Iniciar scheduler

```bash
# En otra terminal
airflow scheduler
```

### Acceder a la interfaz web

Abre tu navegador en: `http://localhost:8080`

- Usuario: `admin`
- Contraseña: `admin` (cambiar en producción)

### Ejecutar DAG manualmente

```bash
# Habilitar DAG
airflow dags unpause dbt_churn_prediction_pipeline

# Ejecutar DAG manualmente
airflow dags trigger dbt_churn_prediction_pipeline
```

## 📊 DAG: dbt_churn_prediction_pipeline

### Tareas del Pipeline

1. **generate_data**: Genera datos de prueba usando `generate_data.py`
2. **dbt_deps**: Instala dependencias de dbt
3. **dbt_compile**: Compila todos los modelos dbt
4. **dbt_run_staging**: Ejecuta modelos de staging
5. **dbt_run_intermediate**: Ejecuta modelos intermedios
6. **dbt_run_marts**: Ejecuta modelos finales (marts)
7. **dbt_snapshot**: Ejecuta snapshots SCD Type 2
8. **dbt_test**: Ejecuta tests de calidad de datos
9. **dbt_docs_generate**: Genera documentación

### Flujo de Ejecución

```
generate_data
    ↓
dbt_deps
    ↓
dbt_compile
    ↓
dbt_run_staging
    ↓
dbt_run_intermediate
    ↓
dbt_run_marts
    ↓
    ├──→ dbt_snapshot ──→ dbt_docs_generate
    └──→ dbt_test ──────→ dbt_docs_generate
```

### Programación

- **Schedule**: Diario (`@daily`)
- **Start Date**: Hace 1 día
- **Catchup**: Deshabilitado

## 🔧 Configuración Avanzada

### Variables de Airflow

Puedes configurar variables personalizadas en la UI de Airflow:

- `dbt_project_dir`: Ruta al directorio del proyecto dbt
- `dbt_profiles_dir`: Ruta al directorio de profiles
- `db_path`: Ruta a la base de datos DuckDB

### Conexiones

Si necesitas conexiones externas, configúralas en la UI:
- Admin → Connections → Add

### Notificaciones

Para configurar notificaciones por email, edita `default_args` en el DAG:

```python
default_args = {
    'email': ['tu-email@example.com'],
    'email_on_failure': True,
    'email_on_retry': True,
}
```

## 🐛 Troubleshooting

### Error: "DAG not found"

- Verifica que `dags_folder` en `airflow.cfg` apunte al directorio correcto
- Verifica que el archivo DAG tenga extensión `.py`
- Revisa los logs: `airflow_home/logs/`

### Error: "Module not found"

- Asegúrate de tener el ambiente virtual activado
- Verifica que todas las dependencias estén instaladas: `pip install -r requirements.txt`

### Error: "dbt command not found"

- Verifica que dbt esté instalado en el ambiente virtual
- Verifica las rutas en las tareas del DAG

### Ver logs de tareas

```bash
# Ver logs de una tarea específica
airflow tasks logs dbt_churn_prediction_pipeline generate_data 2024-01-01
```

## 📚 Recursos

- [Documentación de Apache Airflow](https://airflow.apache.org/docs/)
- [Airflow Best Practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)
- [dbt Documentation](https://docs.getdbt.com/)

## 🔒 Seguridad

⚠️ **Importante para Producción:**

1. Cambiar contraseña del usuario admin
2. Configurar autenticación adecuada
3. Usar variables de entorno para secretos
4. Configurar SSL/TLS para el webserver
5. Restringir acceso a la base de datos

## 📝 Notas

- Este módulo es independiente del proyecto principal
- Mantiene su propio ambiente virtual y dependencias
- Puede ejecutarse en un servidor separado
- Compatible con Airflow 2.7+

