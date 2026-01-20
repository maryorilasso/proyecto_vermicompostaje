import pandas as pd
import mysql.connector
from mysql.connector import Error
import requests
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def descargar_archivo(url, nombre_archivo):
    """Descarga un archivo desde GitHub"""
    try:
        print(f"Descargando {nombre_archivo}...")
        response = requests.get(url, allow_redirects=True)
        
        if response.status_code == 200:
            with open(nombre_archivo, 'wb') as f:
                f.write(response.content)
            print(f"✓ {nombre_archivo} descargado correctamente")
            return True
        else:
            print(f"✗ Error al descargar {nombre_archivo}: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error al descargar {nombre_archivo}: {str(e)}")
        return False

def crear_conexion():
    """Crea conexión a la base de datos MySQL"""
    try:
        conexion = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            port=int(os.getenv('MYSQL_PORT', '3306')),
            database=os.getenv('MYSQL_DATABASE', 'railway'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', '')
        )
        if conexion.is_connected():
            print("✓ Conexión exitosa a Railway MySQL")
            return conexion
    except Error as e:
        print(f"✗ Error al conectar a MySQL: {e}")
        return None

def cargar_dataset(conexion, archivo_excel, sensor_id):
    """Carga un dataset Excel a la base de datos"""
    try:
        # Leer el archivo Excel
        df = pd.read_excel(archivo_excel)
        print(f"\n Procesando {archivo_excel}...")
        print(f"   Columnas encontradas: {list(df.columns)}")
        print(f"   Total de filas: {len(df)}")
        
        # Mapeo flexible de columnas
        columnas_map = {
            'temperatura': ['Temperatura (°C)', 'Temperatura', 'temperatura', 'temp', 'TEMPERATURA'],
            'humedad': ['Humedad (%)', 'Humedad', 'humedad', 'HUMEDAD'],
            'ph': ['pH', 'ph', 'PH'],
            'peso_kg': ['Sensor de peso (kg)', 'Peso (kg)', 'peso_kg', 'peso', 'PESO'],
            'fecha': ['Fecha', 'fecha', 'FECHA'],
            'dia': ['Día', 'Dia', 'dia', 'DIA']
        }
        
        # Encontrar nombres reales de las columnas
        columnas_reales = {}
        for campo, posibles_nombres in columnas_map.items():
            for nombre in posibles_nombres:
                if nombre in df.columns:
                    columnas_reales[campo] = nombre
                    break
        
        cursor = conexion.cursor()
        registros_insertados = 0
        
        # Insertar cada fila
        for index, row in df.iterrows():
            try:
                # Extraer valores con manejo de columnas opcionales
                temperatura = row[columnas_reales['temperatura']] if 'temperatura' in columnas_reales else None
                humedad = row[columnas_reales['humedad']] if 'humedad' in columnas_reales else None
                ph = row[columnas_reales['ph']] if 'ph' in columnas_reales else None
                peso_kg = row[columnas_reales['peso_kg']] if 'peso_kg' in columnas_reales else None
                dia = row[columnas_reales['dia']] if 'dia' in columnas_reales else index
                
                # Manejar la fecha
                if 'fecha' in columnas_reales:
                    fecha = pd.to_datetime(row[columnas_reales['fecha']])
                else:
                    fecha = pd.Timestamp.now()
                
                # Query de inserción
                query = """
                INSERT INTO lecturas 
                (sensor_id, fecha_hora, temperatura, humedad, ph, peso_kg, dia, validada, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                """
                
                valores = (
                    sensor_id,
                    fecha,
                    temperatura,
                    humedad,
                    ph,
                    peso_kg,
                    dia,
                    1  # validada = 1 (todos los datos históricos se consideran validados)
                )
                
                cursor.execute(query, valores)
                registros_insertados += 1
                
            except Exception as e:
                print(f"   ✗ Error en fila {index}: {str(e)}")
                continue
        
        conexion.commit()
        cursor.close()
        print(f"   ✓ {registros_insertados} registros insertados correctamente")
        return registros_insertados
        
    except Exception as e:
        print(f"   ✗ Error al procesar {archivo_excel}: {str(e)}")
        return 0

def main():
    print("="*60)
    print(" SISTEMA DE CARGA DE DATOS - VERMICOMPOSTAJE")
    print("="*60)
    
    # URLs de los datasets en GitHub (raw)
    base_url = "https://raw.githubusercontent.com/Juankidd/vermicomposting/main/"
    
    urls_datasets = {
        'datasetexp1.xlsx': f'{base_url}datasetexp1.xlsx',
        'datasetexp2.xlsx': f'{base_url}datasetexp2.xlsx',
        'datasetexp3.xlsx': f'{base_url}datasetexp3.xlsx',
        'datasetexp4.xlsx': f'{base_url}datasetexp4.xlsx',
        'datasetexp5.xlsx': f'{base_url}datasetexp5.xlsx',
        'datasetexp6.xlsx': f'{base_url}datasetexp6.xlsx',
        'datasetexp7.xlsx': f'{base_url}datasetexp7.xlsx'
    }
    
    # Paso 1: Descargar datasets
    print("\n PASO 1: Descargando datasets desde GitHub...")
    archivos_descargados = []
    for archivo, url in urls_datasets.items():
        if os.path.exists(archivo):
            print(f"  ⚠ {archivo} ya existe, omitiendo descarga")
            archivos_descargados.append(archivo)
        else:
            if descargar_archivo(url, archivo):
                archivos_descargados.append(archivo)
    
    if not archivos_descargados:
        print("\n✗ No se pudo descargar ningún dataset. Abortando.")
        return
    
    # Paso 2: Conectar a la base de datos
    print("\n🔗 PASO 2: Conectando a la base de datos...")
    conn = crear_conexion()
    
    if not conn:
        print("\n✗ No se pudo conectar a la base de datos. Abortando.")
        return
    
    # Paso 3: Cargar datos
    print("\n PASO 3: Cargando datos a la base de datos...")
    total_registros = 0
    
    for i, archivo in enumerate(archivos_descargados, start=1):
        if os.path.exists(archivo):
            registros = cargar_dataset(conn, archivo, sensor_id=i)
            total_registros += registros
        else:
            print(f"  ⚠ Archivo {archivo} no encontrado, omitiendo...")
    
    # Cerrar conexión
    conn.close()
    
    # Resumen final
    print("\n" + "="*60)
    print(" PROCESO COMPLETADO")
    print("="*60)
    print(f" Total de registros insertados: {total_registros}")
    print(f" Datasets procesados: {len(archivos_descargados)}")
    print("="*60)

if __name__ == "__main__":
    main()