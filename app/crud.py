from sqlalchemy.orm import Session
from app.models import Cancion, Playlist
from typing import List, Optional

# ========== CRUD para Canciones ==========

def crear_cancion(db: Session, titulo: str, artista: str, album: str = None, 
                  duracion: int = None, genero: str = None) -> Cancion:
    """Crear una nueva canción"""
    cancion = Cancion(
        titulo=titulo,
        artista=artista,
        album=album,
        duracion=duracion,
        genero=genero
    )
    db.add(cancion)
    db.commit()
    db.refresh(cancion)
    return cancion

def obtener_cancion(db: Session, cancion_id: int) -> Optional[Cancion]:
    """Obtener una canción por ID"""
    return db.query(Cancion).filter(Cancion.id == cancion_id).first()

def obtener_todas_canciones(db: Session, skip: int = 0, limit: int = 100) -> List[Cancion]:
    """Obtener todas las canciones con paginación"""
    return db.query(Cancion).offset(skip).limit(limit).all()

def actualizar_cancion(db: Session, cancion_id: int, titulo: str = None, 
                       artista: str = None, album: str = None, 
                       duracion: int = None, genero: str = None) -> Optional[Cancion]:
    """Actualizar una canción existente"""
    cancion = db.query(Cancion).filter(Cancion.id == cancion_id).first()
    if not cancion:
        return None
    
    if titulo is not None:
        cancion.titulo = titulo
    if artista is not None:
        cancion.artista = artista
    if album is not None:
        cancion.album = album
    if duracion is not None:
        cancion.duracion = duracion
    if genero is not None:
        cancion.genero = genero
    
    db.commit()
    db.refresh(cancion)
    return cancion

def eliminar_cancion(db: Session, cancion_id: int) -> bool:
    """Eliminar una canción"""
    cancion = db.query(Cancion).filter(Cancion.id == cancion_id).first()
    if not cancion:
        return False
    
    db.delete(cancion)
    db.commit()
    return True

# ========== CRUD para Playlists ==========

def crear_playlist(db: Session, nombre: str, descripcion: str = None) -> Playlist:
    """Crear una nueva playlist"""
    playlist = Playlist(
        nombre=nombre,
        descripcion=descripcion
    )
    db.add(playlist)
    db.commit()
    db.refresh(playlist)
    return playlist

def obtener_playlist(db: Session, playlist_id: int) -> Optional[Playlist]:
    """Obtener una playlist por ID"""
    return db.query(Playlist).filter(Playlist.id == playlist_id).first()

def obtener_todas_playlists(db: Session, skip: int = 0, limit: int = 100) -> List[Playlist]:
    """Obtener todas las playlists con paginación"""
    return db.query(Playlist).offset(skip).limit(limit).all()

def actualizar_playlist(db: Session, playlist_id: int, nombre: str = None, 
                        descripcion: str = None) -> Optional[Playlist]:
    """Actualizar una playlist existente"""
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        return None
    
    if nombre is not None:
        playlist.nombre = nombre
    if descripcion is not None:
        playlist.descripcion = descripcion
    
    db.commit()
    db.refresh(playlist)
    return playlist

def eliminar_playlist(db: Session, playlist_id: int) -> bool:
    """Eliminar una playlist"""
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        return False
    
    db.delete(playlist)
    db.commit()
    return True

# ========== Operaciones de relación Playlist-Cancion ==========

def agregar_cancion_a_playlist(db: Session, playlist_id: int, cancion_id: int) -> bool:
    """Agregar una canción a una playlist"""
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    cancion = db.query(Cancion).filter(Cancion.id == cancion_id).first()
    
    if not playlist or not cancion:
        return False
    
    if cancion not in playlist.canciones:
        playlist.canciones.append(cancion)
        db.commit()
    
    return True

def eliminar_cancion_de_playlist(db: Session, playlist_id: int, cancion_id: int) -> bool:
    """Eliminar una canción de una playlist"""
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    cancion = db.query(Cancion).filter(Cancion.id == cancion_id).first()
    
    if not playlist or not cancion:
        return False
    
    if cancion in playlist.canciones:
        playlist.canciones.remove(cancion)
        db.commit()
    
    return True
