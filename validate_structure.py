"""
Script de validación estructural que no requiere dependencias instaladas
"""
import sys
import ast
from pathlib import Path

def validate_syntax(file_path):
    """Valida la sintaxis de un archivo Python"""
    try:
        with open(file_path, 'r') as f:
            code = f.read()
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)

def validate_dag_structure(file_path):
    """Valida la estructura del DAG sin importarlo"""
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Verificar que contiene las tareas necesarias
        required_tasks = [
            'generate_data',
            'dbt_deps',
            'dbt_compile',
            'dbt_run_staging',
            'dbt_run_intermediate',
            'dbt_run_marts',
            'dbt_snapshot',
            'dbt_test',
            'dbt_docs_generate'
        ]
        
        missing = []
        for task in required_tasks:
            if f"task_id='{task}'" not in content and f'task_id="{task}"' not in content:
                missing.append(task)
        
        if missing:
            return False, f"Tareas faltantes: {', '.join(missing)}"
        
        # Verificar que tiene definición de DAG
        if 'DAG(' not in content:
            return False, "No se encontró definición de DAG"
        
        # Verificar que tiene BashOperator
        if 'BashOperator' not in content:
            return False, "No se encontraron BashOperator"
        
        # Verificar dependencias entre tareas
        if '>>' not in content:
            return False, "No se encontraron dependencias entre tareas (>>)"
        
        return True, None
    except Exception as e:
        return False, str(e)

def validate_paths():
    """Valida que las rutas del proyecto existen"""
    project_root = Path(__file__).parent.parent
    
    required_files = [
        project_root / "dbt_project.yml",
        project_root / "profiles.yml",
        project_root / "generate_data.py",
    ]
    
    missing = []
    for file_path in required_files:
        if not file_path.exists():
            missing.append(str(file_path.relative_to(project_root.parent)))
    
    if missing:
        return False, f"Archivos faltantes: {', '.join(missing)}"
    
    return True, None

def main():
    """Ejecuta todas las validaciones"""
    print("=" * 60)
    print("🔍 VALIDACIÓN ESTRUCTURAL - AIRFLOW")
    print("=" * 60)
    
    dag_file = Path(__file__).parent / "dags" / "dbt_pipeline_dag.py"
    
    results = []
    
    # Validar sintaxis
    print("\n1. Validando sintaxis del DAG...")
    valid, error = validate_syntax(dag_file)
    if valid:
        print("   ✅ Sintaxis correcta")
    else:
        print(f"   ❌ Error de sintaxis: {error}")
    results.append(("Sintaxis", valid))
    
    # Validar estructura
    print("\n2. Validando estructura del DAG...")
    valid, error = validate_dag_structure(dag_file)
    if valid:
        print("   ✅ Estructura correcta")
        print("   ✅ Todas las tareas requeridas están presentes")
        print("   ✅ DAG definido correctamente")
        print("   ✅ Dependencias entre tareas definidas")
    else:
        print(f"   ❌ Error de estructura: {error}")
    results.append(("Estructura", valid))
    
    # Validar rutas
    print("\n3. Validando rutas del proyecto...")
    valid, error = validate_paths()
    if valid:
        print("   ✅ Todas las rutas requeridas existen")
    else:
        print(f"   ❌ Error de rutas: {error}")
    results.append(("Rutas", valid))
    
    # Validar archivos de configuración
    print("\n4. Validando archivos de configuración...")
    config_files = [
        ("requirements.txt", Path(__file__).parent / "requirements.txt"),
        ("README.md", Path(__file__).parent / "README.md"),
        ("SETUP.md", Path(__file__).parent / "SETUP.md"),
        ("dags/__init__.py", Path(__file__).parent / "dags" / "__init__.py"),
    ]
    
    all_config_ok = True
    for name, path in config_files:
        if path.exists():
            print(f"   ✅ {name} existe")
        else:
            print(f"   ❌ {name} no existe")
            all_config_ok = False
    results.append(("Archivos de configuración", all_config_ok))
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE VALIDACIÓN")
    print("=" * 60)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print("🎉 ¡Todas las validaciones pasaron!")
        print("\n💡 Nota: Para probar la ejecución real, instala las dependencias:")
        print("   cd archived_airflow")
        print("   python3 -m venv venv")
        print("   source venv/bin/activate")
        print("   pip install -r requirements.txt")
        print("   airflow db init")
        return 0
    else:
        print("⚠️  Algunas validaciones fallaron")
        return 1

if __name__ == "__main__":
    sys.exit(main())

