# Flask SQL Server API

API REST simple para ejecutar queries en SQL Server desde la red local.

## 🚀 Instalación

### 1. Crear entorno virtual
```bash
python -m venv venv
```

### 2. Activar entorno virtual
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install flask pyodbc
```

### 4. Ejecutar la API
```bash
python api.py
```

La API se ejecutará en `http://localhost:5000`

## 📋 Endpoints

### `GET /health`
Verifica que la API y la conexión a la base de datos funcionen correctamente.

**Respuesta:**
```json
{
  "status": "healthy",
  "database": "connected", 
  "timestamp": "2025-01-27T10:30:00.000000"
}
```

### `POST /query`
Ejecuta una query SQL en la base de datos.

**Request:**
```json
{
  "query": "SELECT TOP 10 * FROM mi_tabla WHERE columna = ?",
  "params": ["valor_parametro"]
}
```

**Respuesta exitosa:**
```json
{
  "success": true,
  "data": [
    {
      "columna1": "valor1",
      "columna2": "valor2"
    }
  ],
  "timestamp": "2025-01-27T10:30:00.000000",
  "row_count": 1
}
```

**Respuesta con error:**
```json
{
  "success": false,
  "error": "Descripción del error",
  "timestamp": "2025-01-27T10:30:00.000000"
}
```

### `GET /tables`
Lista todas las tablas disponibles en la base de datos.

**Respuesta:**
```json
{
  "success": true,
  "data": [
    {
      "TABLE_SCHEMA": "dbo",
      "TABLE_NAME": "mi_tabla",
      "TABLE_TYPE": "BASE TABLE"
    }
  ],
  "timestamp": "2025-01-27T10:30:00.000000"
}
```

## 📝 Ejemplos de uso

### Usando curl
```bash
# Health check
curl http://localhost:5000/health

# Ejecutar query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT TOP 5 * FROM mi_tabla"}'

# Con parámetros
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT * FROM mi_tabla WHERE id = ?", "params": [123]}'

# Listar tablas
curl http://localhost:5000/tables
```

### Usando Python requests
```python
import requests

# Ejecutar query
response = requests.post('http://localhost:5000/query', 
  json={
    'query': 'SELECT TOP 10 * FROM mi_tabla',
  }
)

data = response.json()
if data['success']:
    print(f"Rows: {data['row_count']}")
    for row in data['data']:
        print(row)
```

## ⚠️ Consideraciones de seguridad

- La API usa `Trusted_Connection=yes`, por lo que debe ejecutarse en un servidor con acceso a la base de datos
- No incluye autenticación - considera agregar tokens o autenticación básica para producción
- Los logs no muestran parámetros de las queries por seguridad
- Usa parámetros preparados (`?`) para prevenir inyección SQL

## 🔧 Configuración

Para cambiar la configuración de la base de datos, modifica el diccionario `DB_CONFIG` en `api.py`:

```python
DB_CONFIG = {
    'driver': 'DRIVER={ODBC Driver 17 for SQL Server}',
    'server': 'SERVER=tu_servidor\\instancia',
    'database': 'DATABASE=tu_base_datos',
    'trusted_connection': 'Trusted_Connection=yes'
}
```