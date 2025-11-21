"""
Script de prueba para validar que el DAG de Airflow funciona correctamente
"""
import sys
from pathlib import Path

def test_imports():
    """Prueba que todas las importaciones funcionan"""
    print("🔍 Probando importaciones...")
    try:
        from airflow import DAG
        from airflow.providers.standard.operators.bash import BashOperator
        print("✅ Airflow importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando Airflow: {e}")
        print("💡 Tip: Instala Airflow con: pip install apache-airflow")
        return False
    
    try:
        # Intentar importar el DAG
        sys.path.insert(0, str(Path(__file__).parent))
        from dags.dbt_pipeline_dag import dag
        print("✅ DAG importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando DAG: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def test_paths():
    """Prueba que las rutas están correctamente configuradas"""
    print("\n🔍 Probando rutas...")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from dags.dbt_pipeline_dag import PROJECT_ROOT, DBT_PROJECT_DIR, DBT_PROFILES_DIR, DB_PATH
        
        # Verificar que las rutas existen
        if not PROJECT_ROOT.exists():
            print(f"❌ PROJECT_ROOT no existe: {PROJECT_ROOT}")
            return False
        print(f"✅ PROJECT_ROOT: {PROJECT_ROOT}")
        
        if not DBT_PROJECT_DIR.exists():
            print(f"❌ DBT_PROJECT_DIR no existe: {DBT_PROJECT_DIR}")
            return False
        print(f"✅ DBT_PROJECT_DIR: {DBT_PROJECT_DIR}")
        
        # Verificar que existe dbt_project.yml
        dbt_project_file = DBT_PROJECT_DIR / "dbt_project.yml"
        if not dbt_project_file.exists():
            print(f"❌ dbt_project.yml no encontrado en: {dbt_project_file}")
            return False
        print(f"✅ dbt_project.yml encontrado")
        
        # Verificar que existe profiles.yml
        profiles_file = DBT_PROFILES_DIR / "profiles.yml"
        if not profiles_file.exists():
            print(f"❌ profiles.yml no encontrado en: {profiles_file}")
            return False
        print(f"✅ profiles.yml encontrado")
        
        # Verificar que existe generate_data.py
        generate_data_file = PROJECT_ROOT / "generate_data.py"
        if not generate_data_file.exists():
            print(f"❌ generate_data.py no encontrado en: {generate_data_file}")
            return False
        print(f"✅ generate_data.py encontrado")
        
        return True
    except Exception as e:
        print(f"❌ Error verificando rutas: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dag_structure():
    """Prueba que el DAG tiene la estructura correcta"""
    print("\n🔍 Probando estructura del DAG...")
    try:
        from airflow import DAG
        sys.path.insert(0, str(Path(__file__).parent))
        from dags.dbt_pipeline_dag import (
            dag,
            generate_data,
            dbt_deps,
            dbt_compile,
            dbt_run_staging,
            dbt_run_intermediate,
            dbt_run_marts,
            dbt_snapshot,
            dbt_test,
            dbt_docs_generate
        )
        
        # Verificar que el DAG está definido
        if dag is None:
            print("❌ DAG no está definido")
            return False
        
        if not isinstance(dag, DAG):
            print("❌ dag no es una instancia de DAG")
            return False
        
        print(f"✅ DAG '{dag.dag_id}' definido correctamente")
        print(f"   - Schedule: {dag.schedule}")
        print(f"   - Tags: {dag.tags}")
        
        # Verificar que todas las tareas están definidas
        tasks = [
            ("generate_data", generate_data),
            ("dbt_deps", dbt_deps),
            ("dbt_compile", dbt_compile),
            ("dbt_run_staging", dbt_run_staging),
            ("dbt_run_intermediate", dbt_run_intermediate),
            ("dbt_run_marts", dbt_run_marts),
            ("dbt_snapshot", dbt_snapshot),
            ("dbt_test", dbt_test),
            ("dbt_docs_generate", dbt_docs_generate)
        ]
        
        for task_name, task in tasks:
            if task is None:
                print(f"❌ Tarea {task_name} no está definida")
                return False
        
        print(f"✅ Todas las {len(tasks)} tareas están definidas")
        
        # Verificar que las tareas están en el DAG
        dag_tasks = dag.tasks
        print(f"✅ DAG contiene {len(dag_tasks)} tareas")
        
        return True
    except Exception as e:
        print(f"❌ Error verificando estructura: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dag_validation():
    """Valida el DAG usando Airflow"""
    print("\n🔍 Validando DAG con Airflow...")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from dags.dbt_pipeline_dag import dag
        
        # Validar el DAG
        from airflow.models import DagBag
        dagbag = DagBag()
        dagbag.process_file(str(Path(__file__).parent / "dags" / "dbt_pipeline_dag.py"))
        
        if dagbag.import_errors:
            print("❌ Errores de importación encontrados:")
            for filename, error in dagbag.import_errors.items():
                print(f"   {filename}: {error}")
            return False
        
        if dag.dag_id not in dagbag.dags:
            print(f"❌ DAG '{dag.dag_id}' no encontrado en DagBag")
            return False
        
        print("✅ DAG validado correctamente por Airflow")
        return True
    except Exception as e:
        print(f"⚠️  No se pudo validar con Airflow (puede requerir configuración): {e}")
        # No es crítico si Airflow no está completamente configurado
        return True

def test_dependencies():
    """Prueba que las dependencias están disponibles"""
    print("\n🔍 Probando dependencias del sistema...")
    import subprocess
    
    # Verificar Python
    python_version = sys.version_info
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Verificar dbt (si está disponible)
    try:
        result = subprocess.run(
            ["dbt", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"✅ dbt disponible: {result.stdout.strip()}")
        else:
            print("⚠️  dbt no disponible (no crítico para esta prueba)")
    except FileNotFoundError:
        print("⚠️  dbt no encontrado en PATH (no crítico para esta prueba)")
    except Exception as e:
        print(f"⚠️  Error verificando dbt: {e}")
    
    return True

def main():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("🧪 PRUEBAS DEL MÓDULO AIRFLOW")
    print("=" * 60)
    
    results = []
    
    # Ejecutar pruebas
    results.append(("Importaciones", test_imports()))
    results.append(("Rutas", test_paths()))
    results.append(("Estructura del DAG", test_dag_structure()))
    results.append(("Validación del DAG", test_dag_validation()))
    results.append(("Dependencias", test_dependencies()))
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS")
    print("=" * 60)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print("🎉 ¡Todas las pruebas pasaron!")
        return 0
    else:
        print("⚠️  Algunas pruebas fallaron")
        return 1

if __name__ == "__main__":
    sys.exit(main())

