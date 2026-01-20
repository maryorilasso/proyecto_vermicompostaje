# Proyecto Vermicompostaje - Documentación Técnica

## 📋 Descripción del Proyecto

Sistema de monitoreo y análisis de datos de vermicompostaje que sincroniza información desde sensores en tiempo real hacia una base de datos en la nube (Railway), permitiendo trabajo colaborativo entre el equipo de desarrollo.

---
**URL de Conexión Completa:**
```
mysql://root:rrFOLBpYBSBLmcucYnMkuATYByrEspss@centerbeam.proxy.rlwy.net:34896/railway
```
---

## 📁 Estructura del Proyecto

```
proyecto_vermicompostaje/
├── .env                          # Variables de entorno (NO subir a Git)
├── .gitignore                    # Archivos ignorados por Git
├── schema.sql                    # Esquema de la base de datos
├── cargar_datos.py              # Script inicial de carga de datos
├── crear_tablas.py              # Crea las tablas en Railway
├── sincronizar_bd.py            # Sincronización en tiempo real
├── conf_user.sql                # Configuración de usuarios (legacy)
├── Credenciales.md              # Este archivo
└── dataset*.xlsx                # Archivos de datos experimentales
```

---

## 🗄️ Esquema de Base de Datos

### Tablas Principales:

1. **sensores**: Información de sensores del sistema
   - Campos: id, codigo, tipo, ubicacion, activo, fecha_instalacion

2. **lecturas**: Datos de mediciones (791+ registros)
   - Campos: id, sensor_id, fecha_hora, temperatura, humedad, ph, peso_kg, dia, validada

3. **lecturas_agregadas**: Promedios y estadísticas
   - Campos: periodo_inicio, periodo_fin, tipo_agregacion, promedios...

4. **usuarios**: Gestión de acceso al sistema
   - Campos: id, username, email, password_hash, rol

5. **alertas**: Sistema de notificaciones
   - Campos: id, sensor_id, parametro, umbrales, nivel_severidad

---

## 🚀 Guía de Configuración para el Equipo

### Requisitos Previos:
- Python 3.8 o superior
- Git (para clonar el repositorio)
- VS Code (recomendado)

### Paso 1: Clonar el Repositorio

```bash
git clone [URL_DEL_REPOSITORIO]
cd proyecto_vermicompostaje
```

### Paso 2: Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto con este contenido:

```env
```

### Paso 3: Instalar Dependencias

```bash
# Instalar todas las librerías necesarias
python -m pip install pandas mysql-connector-python requests openpyxl python-dotenv schedule
```

### Paso 4: Verificar Conexión a Railway

Ejecuta este comando para verificar que te conectas correctamente:

```bash
python crear_tablas.py
```

**Salida esperada:**
```
✓ Conexión exitosa a Railway MySQL
✓ [1] Ejecutado: CREATE TABLE IF NOT EXISTS sensores...
✓ [2] Ejecutado: CREATE TABLE IF NOT EXISTS lecturas...
✓ Tablas creadas exitosamente
```

---

## 💻 Scripts Disponibles

### 1. `crear_tablas.py`
**Propósito:** Crea el esquema completo de la base de datos en Railway.

**Cuándo usar:** Solo la primera vez o si necesitas recrear las tablas.

```bash
python crear_tablas.py
```

### 2. `cargar_datos.py`
**Propósito:** Carga los datasets experimentales (Excel) a la base de datos.

**Cuándo usar:** Para cargar datos históricos de los experimentos.

```bash
python cargar_datos.py
```

**Salida esperada:**
```
🔗 PASO 1: Descargando archivos desde GitHub...
✓ datasetexp1.xlsx descargado correctamente
...
✓ Conexión exitosa a Railway MySQL
 Procesando datasetexp1.xlsx...
   Registros insertados: 113
============================================================
 PROCESO COMPLETADO
 Total de registros insertados: 791
============================================================
```

### 3. `sincronizar_bd.py` ⭐
**Propósito:** Sincroniza datos en tiempo real desde la BD del profesor hacia Railway.

**Cuándo usar:** Para mantener los datos actualizados automáticamente cada 10 segundos.

```bash
python sincronizar_bd.py
```

**Características:**
- ✅ Sincronización automática cada 10 segundos
- ✅ Evita duplicados automáticamente
- ✅ Logging profesional con estadísticas
- ✅ Ctrl+C para detener

**Salida esperada:**
```
2026-01-20 15:49:20 | INFO | SISTEMA DE SINCRONIZACIÓN INICIADO
2026-01-20 15:49:20 | INFO | Intervalo: cada 10 segundos
2026-01-20 15:49:20 | INFO | ✓ Conexión BD origen exitosa
2026-01-20 15:49:20 | INFO | ✓ Conexión Railway exitosa
2026-01-20 15:49:21 | INFO | Extraídos 150 registros de BD origen
2026-01-20 15:49:22 | INFO | Insertados: 15 | Duplicados: 135
```

---

## 🔧 Integración con Backend

### Configuración en tu aplicación:

**Python (Flask/FastAPI):**
```python
from dotenv import load_dotenv
import os
import mysql.connector

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv('MYSQL_HOST'),
    port=int(os.getenv('MYSQL_PORT')),
    database=os.getenv('MYSQL_DATABASE'),
    user=os.getenv('MYSQL_USER'),
    password=os.getenv('MYSQL_PASSWORD')
)
```

**Node.js:**
```javascript
require('dotenv').config();
const mysql = require('mysql2');

const connection = mysql.createConnection({
  host: process.env.MYSQL_HOST,
  port: process.env.MYSQL_PORT,
  database: process.env.MYSQL_DATABASE,
  user: process.env.MYSQL_USER,
  password: process.env.MYSQL_PASSWORD
});
```

### Endpoints API Sugeridos:

```
GET  /api/sensores              # Listar todos los sensores
GET  /api/sensores/:id          # Obtener sensor específico
GET  /api/lecturas              # Listar lecturas (paginado)
GET  /api/lecturas/sensor/:id   # Lecturas de un sensor
GET  /api/estadisticas          # Estadísticas agregadas
POST /api/lecturas              # Crear nueva lectura
```

---

## 🛠️ Herramientas de Desarrollo

### VS Code - Extensión MySQL
Para visualizar la base de datos directamente en VS Code:

1. Instalar extensión: `MySQL` (cweijan.vscode-mysql-client2)
2. Presionar `Ctrl+Alt+D`
3. Crear nueva conexión MySQL con las credenciales de Railway
4. Explorar tablas, ejecutar queries, ver datos en tiempo real

### Consultas SQL Útiles:

```sql
-- Ver todos los sensores
SELECT * FROM sensores;

-- Contar lecturas por sensor
SELECT sensor_id, COUNT(*) as total 
FROM lecturas 
GROUP BY sensor_id;

-- Últimas 10 lecturas
SELECT * FROM lecturas 
ORDER BY fecha_hora DESC 
LIMIT 10;

-- Promedio de temperatura por sensor
SELECT sensor_id, AVG(temperatura) as temp_promedio
FROM lecturas
GROUP BY sensor_id;
```

---

## 📊 Estado Actual del Proyecto

✅ Base de datos en Railway configurada y funcionando  
✅ 5 tablas creadas (sensores, lecturas, usuarios, alertas, lecturas_agregadas)  
✅ 7 sensores registrados (Experimentos 1-7)  
✅ 791+ registros de datos históricos cargados  
✅ Sistema de sincronización en tiempo real implementado  
✅ Acceso compartido para todo el equipo  


## 📝 Notas Adicionales

- La base de datos en Railway tiene un plan gratuito con límites. Monitorear uso.
- Los datos se sincronizan desde la BD del profesor (requiere autorización de IP).
- Mantener backups periódicos de los datos importantes.
- Documentar cualquier cambio en el esquema de la base de datos.

---

**Última actualización:** 20 de enero de 2026
