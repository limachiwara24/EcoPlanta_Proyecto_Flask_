from datetime import date, timedelta
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from .models import Planta, TipoPlanta, RegistroCuidado, Programacion, Responsable, Ubicacion, TipoCuidado

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def landing():
    return render_template("landing.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    hoy = date.today()
    riego = TipoCuidado.query.filter_by(nombre="Riego").first()
    pendientes_riego = 0
    if riego:
        pendientes_riego = Programacion.query.filter(
            Programacion.tipo_cuidado_id == riego.id,
            Programacion.proxima_fecha <= hoy
        ).count()
    proximas = Programacion.query.filter(
        Programacion.proxima_fecha > hoy,
        Programacion.proxima_fecha <= hoy + timedelta(days=14)
    ).order_by(Programacion.proxima_fecha.asc()).limit(5).all()
    datos = {
        "plantas": Planta.query.count(),
        "tipos": TipoPlanta.query.count(),
        "cuidados": RegistroCuidado.query.count(),
        "programaciones": Programacion.query.count(),
        "responsables": Responsable.query.filter(Responsable.cargo != "Administración").count(),
        "ubicaciones": Ubicacion.query.count(),
        "riegos_pendientes": pendientes_riego,
        "actividades_proximas": len(proximas),
    }
    recientes = RegistroCuidado.query.order_by(RegistroCuidado.fecha.desc()).limit(5).all()
    return render_template("dashboard/index.html", datos=datos, recientes=recientes, proximas=proximas)
