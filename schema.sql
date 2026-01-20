-- ============================================================================
-- SCRIPT SIMPLIFICADO PARA CREAR TABLAS
-- Base de Datos: Railway (vermicompostaje_db)
-- ============================================================================

-- Railway ya tiene la base de datos 'railway', no es necesario crear otra
-- USE railway;

-- ============================================================================
-- TABLA 1: SENSORES
-- ============================================================================
CREATE TABLE IF NOT EXISTS sensores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    tipo ENUM('temperatura', 'humedad', 'ph', 'peso', 'multisensor') NOT NULL,
    ubicacion VARCHAR(100),
    activo BOOLEAN DEFAULT TRUE,
    fecha_instalacion DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================================
-- TABLA 2: LECTURAS (datos de los sensores)
-- ============================================================================
CREATE TABLE IF NOT EXISTS lecturas (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    fecha_hora DATETIME NOT NULL,
    temperatura DECIMAL(5,2),
    humedad DECIMAL(5,2),
    ph DECIMAL(4,2),
    peso_kg DECIMAL(10,3),
    dia INT,
    validada BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (sensor_id) REFERENCES sensores(id) ON DELETE CASCADE,
    INDEX idx_sensor_fecha (sensor_id, fecha_hora),
    INDEX idx_fecha (fecha_hora)
) ENGINE=InnoDB;

-- ============================================================================
-- TABLA 3: LECTURAS_AGREGADAS (promedios por hora/día)
-- ============================================================================
CREATE TABLE IF NOT EXISTS lecturas_agregadas (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    periodo_inicio DATETIME NOT NULL,
    periodo_fin DATETIME NOT NULL,
    tipo_agregacion ENUM('horaria', 'diaria', 'semanal') NOT NULL,
    temperatura_avg DECIMAL(5,2),
    temperatura_min DECIMAL(5,2),
    temperatura_max DECIMAL(5,2),
    humedad_avg DECIMAL(5,2),
    ph_avg DECIMAL(4,2),
    peso_avg_kg DECIMAL(10,3),
    num_lecturas INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (sensor_id) REFERENCES sensores(id) ON DELETE CASCADE,
    INDEX idx_sensor_periodo (sensor_id, periodo_inicio)
) ENGINE=InnoDB;

-- ============================================================================
-- TABLA 4: USUARIOS
-- ============================================================================
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nombre_completo VARCHAR(100),
    rol ENUM('administrador', 'operador', 'investigador') NOT NULL DEFAULT 'operador',
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================================
-- TABLA 5: ALERTAS
-- ============================================================================
CREATE TABLE IF NOT EXISTS alertas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    parametro ENUM('temperatura', 'humedad', 'ph', 'peso') NOT NULL,
    umbral_min DECIMAL(10,2),
    umbral_max DECIMAL(10,2),
    nivel_severidad ENUM('info', 'warning', 'critical') DEFAULT 'warning',
    mensaje_alerta TEXT,
    activa BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (sensor_id) REFERENCES sensores(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- INSERTAR SENSORES DE LOS 7 EXPERIMENTOS
-- ============================================================================
INSERT INTO sensores (id, codigo, tipo, ubicacion, activo, fecha_instalacion) VALUES
(1, 'SENSOR-001', 'multisensor', 'Experimento 1', TRUE, '2024-01-01'),
(2, 'SENSOR-002', 'multisensor', 'Experimento 2', TRUE, '2024-01-01'),
(3, 'SENSOR-003', 'multisensor', 'Experimento 3', TRUE, '2024-01-01'),
(4, 'SENSOR-004', 'multisensor', 'Experimento 4', TRUE, '2024-01-01'),
(5, 'SENSOR-005', 'multisensor', 'Experimento 5', TRUE, '2024-01-01'),
(6, 'SENSOR-006', 'multisensor', 'Experimento 6', TRUE, '2024-01-01'),
(7, 'SENSOR-007', 'multisensor', 'Experimento 7', TRUE, '2024-01-01')
ON DUPLICATE KEY UPDATE 
    codigo=VALUES(codigo), 
    ubicacion=VALUES(ubicacion);

-- ============================================================================
-- VERIFICAR QUE TODO SE CREÓ CORRECTAMENTE
-- ============================================================================
-- SHOW TABLES;
-- SELECT * FROM sensores;
