from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db, login_manager

class Rol(db.Model):
    __tablename__ = "roles"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(40), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    usuarios = db.relationship("Usuario", back_populates="rol")

class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"
    id = db.Column(db.Integer, primary_key=True)
    rol_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    activo = db.Column(db.Boolean, default=True, nullable=False)
    rol = db.relationship("Rol", back_populates="usuarios")
    responsable = db.relationship("Responsable", back_populates="usuario", uselist=False)
    notificaciones = db.relationship("Notificacion", back_populates="usuario")
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    @property
    def es_admin(self):
        return self.rol and self.rol.nombre == "Administrador"

class Responsable(db.Model):
    __tablename__ = "responsables"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), unique=True, nullable=False)
    telefono = db.Column(db.String(30))
    cargo = db.Column(db.String(80))
    usuario = db.relationship("Usuario", back_populates="responsable")
    asignaciones = db.relationship("Asignacion", back_populates="responsable")
    cuidados = db.relationship("RegistroCuidado", back_populates="responsable")

class TipoPlanta(db.Model):
    __tablename__ = "tipos_plantas"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    plantas = db.relationship("Planta", back_populates="tipo")

class Ubicacion(db.Model):
    __tablename__ = "ubicaciones"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    plantas = db.relationship("Planta", back_populates="ubicacion")

class Planta(db.Model):
    __tablename__ = "plantas"
    id = db.Column(db.Integer, primary_key=True)
    tipo_id = db.Column(db.Integer, db.ForeignKey("tipos_plantas.id"), nullable=False)
    ubicacion_id = db.Column(db.Integer, db.ForeignKey("ubicaciones.id"), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    especie = db.Column(db.String(100))
    fecha_registro = db.Column(db.Date, default=datetime.utcnow)
    descripcion = db.Column(db.Text)
    estado = db.Column(db.String(30), default="Saludable")
    tipo = db.relationship("TipoPlanta", back_populates="plantas")
    ubicacion = db.relationship("Ubicacion", back_populates="plantas")
    asignaciones = db.relationship("Asignacion", back_populates="planta", cascade="all, delete-orphan")
    programaciones = db.relationship("Programacion", back_populates="planta", cascade="all, delete-orphan")
    cuidados = db.relationship("RegistroCuidado", back_populates="planta", cascade="all, delete-orphan")

class Asignacion(db.Model):
    __tablename__ = "asignaciones"
    id = db.Column(db.Integer, primary_key=True)
    planta_id = db.Column(db.Integer, db.ForeignKey("plantas.id"), nullable=False)
    responsable_id = db.Column(db.Integer, db.ForeignKey("responsables.id"), nullable=False)
    fecha_asignacion = db.Column(db.Date, default=datetime.utcnow)
    planta = db.relationship("Planta", back_populates="asignaciones")
    responsable = db.relationship("Responsable", back_populates="asignaciones")

class TipoCuidado(db.Model):
    __tablename__ = "tipos_cuidados"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    programaciones = db.relationship("Programacion", back_populates="tipo_cuidado")
    cuidados = db.relationship("RegistroCuidado", back_populates="tipo_cuidado")

class Programacion(db.Model):
    __tablename__ = "programaciones"
    id = db.Column(db.Integer, primary_key=True)
    planta_id = db.Column(db.Integer, db.ForeignKey("plantas.id"), nullable=False)
    tipo_cuidado_id = db.Column(db.Integer, db.ForeignKey("tipos_cuidados.id"), nullable=False)
    frecuencia = db.Column(db.String(60), nullable=False)
    proxima_fecha = db.Column(db.Date, nullable=False)
    observaciones = db.Column(db.Text)
    planta = db.relationship("Planta", back_populates="programaciones")
    tipo_cuidado = db.relationship("TipoCuidado", back_populates="programaciones")

class RegistroCuidado(db.Model):
    __tablename__ = "registros_cuidados"
    id = db.Column(db.Integer, primary_key=True)
    planta_id = db.Column(db.Integer, db.ForeignKey("plantas.id"), nullable=False)
    tipo_cuidado_id = db.Column(db.Integer, db.ForeignKey("tipos_cuidados.id"), nullable=False)
    responsable_id = db.Column(db.Integer, db.ForeignKey("responsables.id"))
    fecha = db.Column(db.Date, default=datetime.utcnow, nullable=False)
    observaciones = db.Column(db.Text)
    planta = db.relationship("Planta", back_populates="cuidados")
    tipo_cuidado = db.relationship("TipoCuidado", back_populates="cuidados")
    responsable = db.relationship("Responsable", back_populates="cuidados")
    detalle_insumos = db.relationship("DetalleInsumo", back_populates="registro", cascade="all, delete-orphan")

class Insumo(db.Model):
    __tablename__ = "insumos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    cantidad = db.Column(db.Float, default=0)
    unidad = db.Column(db.String(30), default="unidad")
    detalles = db.relationship("DetalleInsumo", back_populates="insumo")

class DetalleInsumo(db.Model):
    __tablename__ = "detalle_insumos"
    id = db.Column(db.Integer, primary_key=True)
    registro_id = db.Column(db.Integer, db.ForeignKey("registros_cuidados.id"), nullable=False)
    insumo_id = db.Column(db.Integer, db.ForeignKey("insumos.id"), nullable=False)
    cantidad_utilizada = db.Column(db.Float, nullable=False, default=1)
    registro = db.relationship("RegistroCuidado", back_populates="detalle_insumos")
    insumo = db.relationship("Insumo", back_populates="detalles")

class Notificacion(db.Model):
    __tablename__ = "notificaciones"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    titulo = db.Column(db.String(120), nullable=False)
    mensaje = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    estado = db.Column(db.String(20), default="Pendiente")
    usuario = db.relationship("Usuario", back_populates="notificaciones")

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Usuario, int(user_id))
