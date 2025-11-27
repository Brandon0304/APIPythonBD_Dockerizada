from flask import Flask, request, jsonify
from app.database import init_db, get_db
from app import crud
from app.models import Cancion, Playlist
import time

app = Flask(__name__)

# Esperar a que la base de datos esté lista
def wait_for_db():
    import psycopg2
    import os
    
    max_retries = 30
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "db"),
                database=os.getenv("DB_NAME", "canciones_db"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", "postgres")
            )
            conn.close()
            print("✓ Conexión a la base de datos exitosa")
            return True
        except psycopg2.OperationalError:
            retry_count += 1
            print(f"Esperando a la base de datos... ({retry_count}/{max_retries})")
            time.sleep(2)
    
    print("✗ No se pudo conectar a la base de datos")
    return False

# Inicializar la base de datos al iniciar la aplicación
@app.before_request
def before_first_request():
    if not hasattr(app, 'db_initialized'):
        wait_for_db()
        init_db()
        app.db_initialized = True
        print("✓ Base de datos inicializada")

# ========== Endpoints para Canciones ==========

@app.route('/canciones', methods=['POST'])
def crear_cancion_endpoint():
    """Crear una nueva canción"""
    data = request.get_json()
    
    if not data or 'titulo' not in data or 'artista' not in data:
        return jsonify({'error': 'Título y artista son requeridos'}), 400
    
    db = next(get_db())
    cancion = crud.crear_cancion(
        db=db,
        titulo=data['titulo'],
        artista=data['artista'],
        album=data.get('album'),
        duracion=data.get('duracion'),
        genero=data.get('genero')
    )
    
    return jsonify(cancion.to_dict()), 201

@app.route('/canciones', methods=['GET'])
def obtener_canciones_endpoint():
    """Obtener todas las canciones"""
    skip = request.args.get('skip', 0, type=int)
    limit = request.args.get('limit', 100, type=int)
    
    db = next(get_db())
    canciones = crud.obtener_todas_canciones(db=db, skip=skip, limit=limit)
    
    return jsonify([cancion.to_dict() for cancion in canciones]), 200

@app.route('/canciones/<int:cancion_id>', methods=['GET'])
def obtener_cancion_endpoint(cancion_id):
    """Obtener una canción por ID"""
    db = next(get_db())
    cancion = crud.obtener_cancion(db=db, cancion_id=cancion_id)
    
    if not cancion:
        return jsonify({'error': 'Canción no encontrada'}), 404
    
    return jsonify(cancion.to_dict()), 200

@app.route('/canciones/<int:cancion_id>', methods=['PUT'])
def actualizar_cancion_endpoint(cancion_id):
    """Actualizar una canción"""
    data = request.get_json()
    
    db = next(get_db())
    cancion = crud.actualizar_cancion(
        db=db,
        cancion_id=cancion_id,
        titulo=data.get('titulo'),
        artista=data.get('artista'),
        album=data.get('album'),
        duracion=data.get('duracion'),
        genero=data.get('genero')
    )
    
    if not cancion:
        return jsonify({'error': 'Canción no encontrada'}), 404
    
    return jsonify(cancion.to_dict()), 200

@app.route('/canciones/<int:cancion_id>', methods=['DELETE'])
def eliminar_cancion_endpoint(cancion_id):
    """Eliminar una canción"""
    db = next(get_db())
    eliminada = crud.eliminar_cancion(db=db, cancion_id=cancion_id)
    
    if not eliminada:
        return jsonify({'error': 'Canción no encontrada'}), 404
    
    return jsonify({'mensaje': 'Canción eliminada exitosamente'}), 200

# ========== Endpoints para Playlists ==========

@app.route('/playlists', methods=['POST'])
def crear_playlist_endpoint():
    """Crear una nueva playlist"""
    data = request.get_json()
    
    if not data or 'nombre' not in data:
        return jsonify({'error': 'Nombre es requerido'}), 400
    
    db = next(get_db())
    playlist = crud.crear_playlist(
        db=db,
        nombre=data['nombre'],
        descripcion=data.get('descripcion')
    )
    
    return jsonify(playlist.to_dict()), 201

@app.route('/playlists', methods=['GET'])
def obtener_playlists_endpoint():
    """Obtener todas las playlists"""
    skip = request.args.get('skip', 0, type=int)
    limit = request.args.get('limit', 100, type=int)
    
    db = next(get_db())
    playlists = crud.obtener_todas_playlists(db=db, skip=skip, limit=limit)
    
    return jsonify([playlist.to_dict() for playlist in playlists]), 200

@app.route('/playlists/<int:playlist_id>', methods=['GET'])
def obtener_playlist_endpoint(playlist_id):
    """Obtener una playlist por ID con sus canciones"""
    db = next(get_db())
    playlist = crud.obtener_playlist(db=db, playlist_id=playlist_id)
    
    if not playlist:
        return jsonify({'error': 'Playlist no encontrada'}), 404
    
    return jsonify(playlist.to_dict(include_canciones=True)), 200

@app.route('/playlists/<int:playlist_id>', methods=['PUT'])
def actualizar_playlist_endpoint(playlist_id):
    """Actualizar una playlist"""
    data = request.get_json()
    
    db = next(get_db())
    playlist = crud.actualizar_playlist(
        db=db,
        playlist_id=playlist_id,
        nombre=data.get('nombre'),
        descripcion=data.get('descripcion')
    )
    
    if not playlist:
        return jsonify({'error': 'Playlist no encontrada'}), 404
    
    return jsonify(playlist.to_dict()), 200

@app.route('/playlists/<int:playlist_id>', methods=['DELETE'])
def eliminar_playlist_endpoint(playlist_id):
    """Eliminar una playlist"""
    db = next(get_db())
    eliminada = crud.eliminar_playlist(db=db, playlist_id=playlist_id)
    
    if not eliminada:
        return jsonify({'error': 'Playlist no encontrada'}), 404
    
    return jsonify({'mensaje': 'Playlist eliminada exitosamente'}), 200

# ========== Endpoints para relación Playlist-Cancion ==========

@app.route('/playlists/<int:playlist_id>/canciones/<int:cancion_id>', methods=['POST'])
def agregar_cancion_a_playlist_endpoint(playlist_id, cancion_id):
    """Agregar una canción a una playlist"""
    db = next(get_db())
    agregada = crud.agregar_cancion_a_playlist(db=db, playlist_id=playlist_id, cancion_id=cancion_id)
    
    if not agregada:
        return jsonify({'error': 'Playlist o canción no encontrada'}), 404
    
    return jsonify({'mensaje': 'Canción agregada a la playlist exitosamente'}), 200

@app.route('/playlists/<int:playlist_id>/canciones/<int:cancion_id>', methods=['DELETE'])
def eliminar_cancion_de_playlist_endpoint(playlist_id, cancion_id):
    """Eliminar una canción de una playlist"""
    db = next(get_db())
    eliminada = crud.eliminar_cancion_de_playlist(db=db, playlist_id=playlist_id, cancion_id=cancion_id)
    
    if not eliminada:
        return jsonify({'error': 'Playlist o canción no encontrada'}), 404
    
    return jsonify({'mensaje': 'Canción eliminada de la playlist exitosamente'}), 200

# ========== Endpoint de salud ==========

@app.route('/health', methods=['GET'])
def health_check():
    """Verificar el estado de la aplicación"""
    return jsonify({'status': 'ok'}), 200

@app.route('/', methods=['GET'])
def index():
    """Página de inicio"""
    return jsonify({
        'mensaje': 'API CRUD de Canciones y Playlists',
        'endpoints': {
            'canciones': '/canciones',
            'playlists': '/playlists',
            'health': '/health'
        }
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
