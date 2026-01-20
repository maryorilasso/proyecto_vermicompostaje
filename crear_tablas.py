import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv()

def crear_tablas():
    """Crea las tablas en la base de datos Railway"""
    try:
        # Conectar a Railway
        conexion = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST'),
            port=int(os.getenv('MYSQL_PORT', '3306')),
            database=os.getenv('MYSQL_DATABASE', 'railway'),
            user=os.getenv('MYSQL_USER'),
            password=os.getenv('MYSQL_PASSWORD')
        )
        
        if conexion.is_connected():
            print("✓ Conexión exitosa a Railway MySQL")
            
            # Leer el archivo schema.sql
            with open('schema.sql', 'r', encoding='utf-8') as f:
                sql_script = f.read()
            
            # Limpiar comentarios y dividir por comandos SQL
            lineas = []
            for linea in sql_script.split('\n'):
                linea = linea.strip()
                # Ignorar líneas vacías y comentarios
                if linea and not linea.startswith('--'):
                    lineas.append(linea)
            
            sql_limpio = ' '.join(lineas)
            comandos = sql_limpio.split(';')
            
            cursor = conexion.cursor()
            
            for i, comando in enumerate(comandos):
                comando = comando.strip()
                if comando:
                    try:
                        cursor.execute(comando)
                        # Mostrar mensaje más claro
                        inicio = comando[:60].replace('\n', ' ')
                        print(f"✓ [{i+1}] Ejecutado: {inicio}...")
                    except Error as e:
                        if "already exists" in str(e):
                            print(f"ℹ [{i+1}] Ya existe (OK): {comando[:60]}...")
                        else:
                            print(f"✗ [{i+1}] Error: {e}")
                            print(f"   Comando: {comando[:100]}...")
            
            conexion.commit()
            print("\n✓ Tablas creadas exitosamente")
            
            cursor.close()
            conexion.close()
            
    except Error as e:
        print(f"✗ Error al conectar: {e}")

if __name__ == "__main__":
    print("🔧 Creando tablas en Railway...\n")
    crear_tablas()
