"""
Sistema de Sincronización de Base de Datos
Proyecto: Vermicompostaje
Descripción: Sincroniza datos en tiempo real desde BD externa hacia Railway
"""

import mysql.connector
from mysql.connector import Error
import pandas as pd
import schedule
import time
import logging
from datetime import datetime
from dotenv import load_dotenv
import os

# Configuración de logging profesional
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

class DatabaseSync:
    """Gestor de sincronización entre bases de datos"""
    
    def __init__(self):
        """Inicializa las configuraciones de conexión"""
        self.config_origen = {
            'host': '132.148.182.196',
            'user': 'demia',
            'password': 'proyectodemia2026',
            'database': 'vermicompost'
        }
        
        self.config_destino = {
            'host': os.getenv('MYSQL_HOST'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'user': os.getenv('MYSQL_USER'),
            'password': os.getenv('MYSQL_PASSWORD'),
            'database': os.getenv('MYSQL_DATABASE')
        }
        
        self.estadisticas = {
            'total_sincronizaciones': 0,
            'total_insertados': 0,
            'total_duplicados': 0,
            'errores': 0
        }
    
    def conectar_origen(self):
        """Establece conexión con la base de datos origen"""
        try:
            return mysql.connector.connect(**self.config_origen)
        except Error as e:
            logger.error(f"Error conectando a BD origen: {e}")
            return None
    
    def conectar_destino(self):
        """Establece conexión con la base de datos destino (Railway)"""
        try:
            return mysql.connector.connect(**self.config_destino)
        except Error as e:
            logger.error(f"Error conectando a Railway: {e}")
            return None
    
    def extraer_datos(self):
        """Extrae datos de la BD origen"""
        conexion = self.conectar_origen()
        if not conexion:
            return None
        
        try:
            cursor = conexion.cursor()
            query = "SELECT id, fecha, temperatura, humedad, ph FROM sensores"
            cursor.execute(query)
            resultados = cursor.fetchall()
            
            df = pd.DataFrame(
                resultados, 
                columns=['id', 'fecha', 'temperatura', 'humedad', 'ph']
            )
            
            logger.info(f"Extraídos {len(df)} registros de BD origen")
            return df
            
        except Error as e:
            logger.error(f"Error extrayendo datos: {e}")
            return None
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def cargar_datos(self, df):
        """Carga datos en Railway evitando duplicados"""
        if df is None or df.empty:
            logger.warning("No hay datos para cargar")
            return 0, 0
        
        conexion = self.conectar_destino()
        if not conexion:
            return 0, 0
        
        try:
            cursor = conexion.cursor()
            insertados = 0
            duplicados = 0
            
            for _, registro in df.iterrows():
                # Verificar duplicado
                query_check = """
                    SELECT COUNT(*) FROM lecturas 
                    WHERE sensor_id = 1 
                    AND fecha_hora = %s 
                    AND temperatura = %s 
                    AND humedad = %s 
                    AND ph = %s
                """
                cursor.execute(query_check, (
                    registro['fecha'],
                    registro['temperatura'],
                    registro['humedad'],
                    registro['ph']
                ))
                
                existe = cursor.fetchone()[0] > 0
                
                if not existe:
                    # Insertar registro
                    query_insert = """
                        INSERT INTO lecturas 
                        (sensor_id, fecha_hora, temperatura, humedad, ph, validada, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, NOW())
                    """
                    valores = (
                        1,
                        registro['fecha'],
                        registro['temperatura'],
                        registro['humedad'],
                        registro['ph'],
                        True
                    )
                    cursor.execute(query_insert, valores)
                    insertados += 1
                else:
                    duplicados += 1
            
            conexion.commit()
            logger.info(f"Insertados: {insertados} | Duplicados: {duplicados}")
            
            return insertados, duplicados
            
        except Error as e:
            logger.error(f"Error cargando datos: {e}")
            self.estadisticas['errores'] += 1
            return 0, 0
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def sincronizar(self):
        """Ejecuta el proceso completo de sincronización"""
        logger.info("Iniciando sincronización...")
        
        # Extraer datos
        df = self.extraer_datos()
        
        if df is not None:
            # Cargar datos
            insertados, duplicados = self.cargar_datos(df)
            
            # Actualizar estadísticas
            self.estadisticas['total_sincronizaciones'] += 1
            self.estadisticas['total_insertados'] += insertados
            self.estadisticas['total_duplicados'] += duplicados
            
            logger.info(
                f"Sincronización completada | "
                f"Total acumulado: {self.estadisticas['total_insertados']} registros"
            )
        else:
            logger.warning("Sincronización fallida")
            self.estadisticas['errores'] += 1
    
    def verificar_conexiones(self):
        """Verifica que ambas conexiones funcionen"""
        logger.info("Verificando conexiones...")
        
        # Test conexión origen
        conn_origen = self.conectar_origen()
        if conn_origen and conn_origen.is_connected():
            logger.info("✓ Conexión BD origen exitosa")
            conn_origen.close()
        else:
            logger.error("✗ Fallo conexión BD origen")
            return False
        
        # Test conexión destino
        conn_destino = self.conectar_destino()
        if conn_destino and conn_destino.is_connected():
            logger.info("✓ Conexión Railway exitosa")
            conn_destino.close()
        else:
            logger.error("✗ Fallo conexión Railway")
            return False
        
        return True
    
    def iniciar(self, intervalo=10):
        """Inicia sincronización automática"""
        logger.info("="*60)
        logger.info("SISTEMA DE SINCRONIZACIÓN INICIADO")
        logger.info(f"Intervalo: cada {intervalo} segundos")
        logger.info("Presione Ctrl+C para detener")
        logger.info("="*60)
        
        if not self.verificar_conexiones():
            logger.error("No se pudo iniciar: error en conexiones")
            return
        
        # Primera sincronización
        self.sincronizar()
        
        # Programar sincronizaciones
        schedule.clear()
        schedule.every(intervalo).seconds.do(self.sincronizar)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\nSistema detenido por usuario")
            self.mostrar_estadisticas()
    
    def mostrar_estadisticas(self):
        """Muestra estadísticas finales"""
        logger.info("="*60)
        logger.info("ESTADÍSTICAS FINALES")
        logger.info(f"Sincronizaciones: {self.estadisticas['total_sincronizaciones']}")
        logger.info(f"Registros insertados: {self.estadisticas['total_insertados']}")
        logger.info(f"Duplicados omitidos: {self.estadisticas['total_duplicados']}")
        logger.info(f"Errores: {self.estadisticas['errores']}")
        logger.info("="*60)


def main():
    """Función principal"""
    sync = DatabaseSync()
    sync.iniciar(intervalo=10)


if __name__ == "__main__":
    main()
