from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.database import Base

# Tabla intermedia para la relación muchos a muchos entre Playlist y Cancion
playlist_cancion = Table(
    'playlist_cancion',
    Base.metadata,
    Column('playlist_id', Integer, ForeignKey('playlists.id', ondelete='CASCADE')),
    Column('cancion_id', Integer, ForeignKey('canciones.id', ondelete='CASCADE'))
)

class Cancion(Base):
    __tablename__ = 'canciones'
    
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(200), nullable=False)
    artista = Column(String(200), nullable=False)
    album = Column(String(200))
    duracion = Column(Integer)  # Duración en segundos
    genero = Column(String(100))
    
    # Relación muchos a muchos con playlists
    playlists = relationship(
        "Playlist",
        secondary=playlist_cancion,
        back_populates="canciones"
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'artista': self.artista,
            'album': self.album,
            'duracion': self.duracion,
            'genero': self.genero
        }

class Playlist(Base):
    __tablename__ = 'playlists'
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(String(500))
    
    # Relación muchos a muchos con canciones
    canciones = relationship(
        "Cancion",
        secondary=playlist_cancion,
        back_populates="playlists"
    )
    
    def to_dict(self, include_canciones=False):
        result = {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion
        }
        if include_canciones:
            result['canciones'] = [cancion.to_dict() for cancion in self.canciones]
        return result
