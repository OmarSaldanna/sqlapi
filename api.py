from flask import Flask, request, jsonify
import pyodbc
import logging
from datetime import datetime
import traceback

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuración de la base de datos
DB_CONFIG = {
    'driver': 'DRIVER={ODBC Driver 17 for SQL Server}',
    'server': 'SERVER=SVRDBQAHIR01\\DWHQA',
    'database': 'DATABASE=COREBIDB',
    'trusted_connection': 'Trusted_Connection=yes'
}

def get_db_connection():
    """Crear conexión a la base de datos"""
    try:
        connection_string = ';'.join(DB_CONFIG.values())
        conn = pyodbc.connect(connection_string)
        return conn
    except Exception as e:
        logger.error(f"Error conectando a la base de datos: {str(e)}")
        raise

def execute_query(query, params=None):
    """Ejecutar query y retornar resultados"""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        # Si es una query SELECT, obtener resultados
        if query.strip().upper().startswith('SELECT'):
            columns = [column[0] for column in cursor.description]
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            return results
        else:
            # Para INSERT, UPDATE, DELETE
            conn.commit()
            return {"affected_rows": cursor.rowcount}
            
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Error ejecutando query: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que la API está funcionando"""
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/query', methods=['POST'])
def execute_sql_query():
    """Endpoint principal para ejecutar queries SQL"""
    try:
        # Validar que se envió JSON
        if not request.is_json:
            return jsonify({
                "success": False,
                "error": "Content-Type debe ser application/json"
            }), 400
        
        data = request.get_json()
        
        # Validar que se envió la query
        if 'query' not in data:
            return jsonify({
                "success": False,
                "error": "El campo 'query' es requerido"
            }), 400
        
        query = data['query']
        params = data.get('params', None)
        
        # Log de la query (sin parámetros por seguridad)
        logger.info(f"Ejecutando query: {query[:100]}...")
        
        # Ejecutar la query
        results = execute_query(query, params)
        
        return jsonify({
            "success": True,
            "data": results,
            "timestamp": datetime.now().isoformat(),
            "row_count": len(results) if isinstance(results, list) else None
        }), 200
        
    except Exception as e:
        logger.error(f"Error en /query: {str(e)}")
        logger.error(traceback.format_exc())
        
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/tables', methods=['GET'])
def get_tables():
    """Endpoint para listar las tablas disponibles"""
    try:
        query = """
        SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_SCHEMA, TABLE_NAME
        """
        
        results = execute_query(query)
        
        return jsonify({
            "success": True,
            "data": results,
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error en /tables: {str(e)}")
        
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint no encontrado"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Error interno del servidor"
    }), 500

if __name__ == '__main__':
    print("🚀 Iniciando Flask SQL Server API...")
    print("📋 Endpoints disponibles:")
    print("  GET  /health - Health check")
    print("  POST /query  - Ejecutar query SQL")
    print("  GET  /tables - Listar tablas")
    print("\n🔧 Ejecutándose en: http://localhost:5000")
    
    # Ejecutar en modo development
    app.run(host='0.0.0.0', port=5000, debug=True)