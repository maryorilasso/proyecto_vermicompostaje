-- Crear usuario específico para la aplicación
CREATE USER 'vermicompostaje_user'@'localhost' IDENTIFIED BY 'BISITE2026_Vermicompostaje!';

-- Otorgar permisos específicos (solo los necesarios)
GRANT SELECT, INSERT, UPDATE, DELETE ON vermicompostaje_db.* TO 'vermicompostaje_user'@'localhost';

-- Aplicar cambios
FLUSH PRIVILEGES;

-- Verificar permisos
SHOW GRANTS FOR 'vermicompostaje_user'@'localhost';