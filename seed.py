from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import (
    Rol, Usuario, Responsable, TipoPlanta, Ubicacion, Planta,
    TipoCuidado, Programacion, RegistroCuidado, Insumo, Asignacion
)

app = create_app()

with app.app_context():
    # Roles
    admin_rol = Rol.query.filter_by(nombre="Administrador").first()
    if not admin_rol:
        admin_rol = Rol(nombre="Administrador", descripcion="Acceso completo al sistema")
        db.session.add(admin_rol)
    empleado_rol = Rol.query.filter_by(nombre="Empleado").first()
    if not empleado_rol:
        empleado_rol = Rol(nombre="Empleado", descripcion="Registra y consulta cuidados")
        db.session.add(empleado_rol)
    db.session.commit()

    # Tipos de plantas
    tipos = {
        "Suculentas": "Plantas que almacenan agua en sus hojas o tallos.",
        "Plantas de interior": "Especies adecuadas para espacios interiores.",
        "Plantas ornamentales": "Plantas utilizadas para decorar espacios.",
        "Aromáticas": "Plantas con aroma y usos culinarios.",
        "Tropicales": "Plantas que prefieren ambientes cálidos y húmedos.",
        "Cactus": "Plantas adaptadas a condiciones secas."
    }
    for nombre, descripcion in tipos.items():
        if not TipoPlanta.query.filter_by(nombre=nombre).first():
            db.session.add(TipoPlanta(nombre=nombre, descripcion=descripcion))
    db.session.commit()

    # Ubicaciones
    ubicaciones = {
        "Invernadero principal": "Área de cultivo protegida.",
        "Patio central": "Jardín exterior del establecimiento.",
        "Recepción": "Sector de ingreso y bienvenida.",
        "Oficina administrativa": "Plantas decorativas de oficina.",
        "Vivero secundario": "Área de crecimiento y recuperación."
    }
    for nombre, descripcion in ubicaciones.items():
        if not Ubicacion.query.filter_by(nombre=nombre).first():
            db.session.add(Ubicacion(nombre=nombre, descripcion=descripcion))
    db.session.commit()

    # Tipos de cuidado
    cuidados = {
        "Riego": "Aplicación de agua según las necesidades de la planta.",
        "Fertilización": "Aplicación de nutrientes.",
        "Poda": "Retiro de hojas y ramas secas.",
        "Limpieza": "Limpieza de hojas y macetas.",
        "Control de plagas": "Revisión y prevención de plagas."
    }
    for nombre, descripcion in cuidados.items():
        if not TipoCuidado.query.filter_by(nombre=nombre).first():
            db.session.add(TipoCuidado(nombre=nombre, descripcion=descripcion))
    db.session.commit()

    # Usuarios y responsables: 1 administrador + 5 cuidadores
    personas = [
        ("Administrador", "admin@ecoplanta.com", "Admin123*", "Administración", "70000001"),
        ("María Fernanda López", "maria@ecoplanta.com", "Planta123*", "Cuidadora", "70000002"),
        ("Carlos Andrés Rojas", "carlos@ecoplanta.com", "Planta123*", "Jardinero", "70000003"),
        ("Lucía Fernández", "lucia@ecoplanta.com", "Planta123*", "Especialista en plantas", "70000004"),
        ("Diego Martínez", "diego@ecoplanta.com", "Planta123*", "Técnico de vivero", "70000005"),
        ("Valeria Quispe", "valeria@ecoplanta.com", "Planta123*", "Auxiliar de jardinería", "70000006"),
    ]
    for i, (nombre, correo, password, cargo, telefono) in enumerate(personas):
        usuario = Usuario.query.filter_by(correo=correo).first()
        if not usuario:
            usuario = Usuario(nombre=nombre, correo=correo,
                              rol_id=(admin_rol.id if i == 0 else empleado_rol.id))
            usuario.set_password(password)
            db.session.add(usuario)
            db.session.flush()
        if not Responsable.query.filter_by(usuario_id=usuario.id).first():
            db.session.add(Responsable(usuario_id=usuario.id, cargo=cargo, telefono=telefono))
    db.session.commit()

    # Doce plantas de ejemplo
    tipo_map = {x.nombre: x.id for x in TipoPlanta.query.all()}
    ubic_map = {x.nombre: x.id for x in Ubicacion.query.all()}
    plantas_demo = [
        ("Monstera", "Monstera deliciosa", "Plantas de interior", "Invernadero principal", "Saludable"),
        ("Sansevieria", "Dracaena trifasciata", "Plantas de interior", "Recepción", "Saludable"),
        ("Echeveria", "Echeveria elegans", "Suculentas", "Patio central", "Saludable"),
        ("Cactus de Navidad", "Schlumbergera", "Cactus", "Vivero secundario", "En observación"),
        ("Lavanda", "Lavandula angustifolia", "Aromáticas", "Patio central", "Saludable"),
        ("Helecho", "Nephrolepis exaltata", "Plantas de interior", "Invernadero principal", "Saludable"),
        ("Anturio", "Anthurium andraeanum", "Tropicales", "Recepción", "Saludable"),
        ("Potos", "Epipremnum aureum", "Plantas de interior", "Oficina administrativa", "Saludable"),
        ("Aloe vera", "Aloe barbadensis", "Suculentas", "Patio central", "Saludable"),
        ("Cinta", "Chlorophytum comosum", "Plantas ornamentales", "Oficina administrativa", "En observación"),
        ("Ficus", "Ficus elastica", "Plantas ornamentales", "Invernadero principal", "Saludable"),
        ("Aglaonema", "Aglaonema commutatum", "Tropicales", "Vivero secundario", "Saludable"),
    ]
    for nombre, especie, tipo, ubicacion, estado in plantas_demo:
        if nombre.strip() and not Planta.query.filter_by(nombre=nombre.strip()).first():
            db.session.add(Planta(nombre=nombre.strip(), especie=especie,
                tipo_id=tipo_map[tipo], ubicacion_id=ubic_map[ubicacion], estado=estado,
                descripcion=f"Registro de ejemplo de {nombre.strip()} para demostrar el sistema."))
    db.session.commit()

    # Insumos
    insumos = [("Abono orgánico", 15, "kg"), ("Tierra preparada", 25, "kg"),
               ("Sustrato para cactus", 10, "kg"), ("Fertilizante líquido", 8, "litros"),
               ("Macetas medianas", 12, "unidades"), ("Guantes de jardinería", 6, "pares")]
    for nombre, cantidad, unidad in insumos:
        if not Insumo.query.filter_by(nombre=nombre).first():
            db.session.add(Insumo(nombre=nombre, cantidad=cantidad, unidad=unidad,
                                  descripcion=f"Insumo disponible para el mantenimiento: {nombre.lower()}."))
    db.session.commit()

    # Asignar plantas a los cuidadores
    responsables = Responsable.query.order_by(Responsable.id).all()
    plantas = Planta.query.order_by(Planta.id).all()
    for i, planta in enumerate(plantas):
        responsable = responsables[(i % (len(responsables)-1)) + 1] if len(responsables) > 1 else responsables[0]
        if not Asignacion.query.filter_by(planta_id=planta.id, responsable_id=responsable.id).first():
            db.session.add(Asignacion(planta_id=planta.id, responsable_id=responsable.id))
    db.session.commit()

    # Ocho riegos vencidos/pendientes y cinco actividades próximas.
    hoy = date.today()
    riego = TipoCuidado.query.filter_by(nombre="Riego").first()
    otros = [TipoCuidado.query.filter_by(nombre=n).first() for n in
             ["Fertilización", "Poda", "Limpieza", "Control de plagas"]]
    for i, planta in enumerate(plantas[:8]):
        existe = Programacion.query.filter_by(planta_id=planta.id, tipo_cuidado_id=riego.id,
                                              observaciones="Demostración: riego pendiente").first()
        if not existe:
            db.session.add(Programacion(planta_id=planta.id, tipo_cuidado_id=riego.id,
                frecuencia="Cada 3 días", proxima_fecha=hoy - timedelta(days=(i % 3) + 1),
                observaciones="Demostración: riego pendiente"))
    for i, planta in enumerate(plantas[8:]):
        tipo = otros[i % len(otros)]
        existe = Programacion.query.filter_by(planta_id=planta.id, tipo_cuidado_id=tipo.id,
                                              observaciones="Demostración: actividad próxima").first()
        if not existe:
            db.session.add(Programacion(planta_id=planta.id, tipo_cuidado_id=tipo.id,
                frecuencia="Según calendario", proxima_fecha=hoy + timedelta(days=i + 1),
                observaciones="Demostración: actividad próxima"))
    # Una actividad próxima adicional para completar cinco
    planta_extra = plantas[0]
    if not Programacion.query.filter_by(planta_id=planta_extra.id, tipo_cuidado_id=otros[0].id,
                                        observaciones="Demostración: actividad próxima").first():
        db.session.add(Programacion(planta_id=planta_extra.id, tipo_cuidado_id=otros[0].id,
            frecuencia="Cada 15 días", proxima_fecha=hoy + timedelta(days=5),
            observaciones="Demostración: actividad próxima"))
    db.session.commit()

    # Historial de cuidados de ejemplo
    for i, planta in enumerate(plantas[:10]):
        tipo = [riego, otros[0], otros[2]][i % 3]
        responsable = responsables[(i % (len(responsables)-1)) + 1] if len(responsables) > 1 else None
        fecha = hoy - timedelta(days=i + 1)
        if not RegistroCuidado.query.filter_by(planta_id=planta.id, tipo_cuidado_id=tipo.id,
                                               fecha=fecha).first():
            db.session.add(RegistroCuidado(planta_id=planta.id, tipo_cuidado_id=tipo.id,
                responsable_id=responsable.id if responsable else None, fecha=fecha,
                observaciones="Cuidado de demostración registrado correctamente."))
    db.session.commit()

    print("Datos de demostración creados correctamente.")
    print("Plantas:", Planta.query.count())
    print("Responsables:", Responsable.query.count())
    print("Ubicaciones:", Ubicacion.query.count())
    print("Usuario administrador: admin@ecoplanta.com")
    print("Contraseña administrador: Admin123*")
    print("Contraseña de cuidadores: Planta123*")
