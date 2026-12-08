from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from .extensions import db
from .models import (Planta, TipoPlanta, Ubicacion, Responsable, TipoCuidado,
                     RegistroCuidado, Programacion, Insumo, Asignacion, Usuario, Rol)

crud_bp = Blueprint("crud", __name__)

CONFIG = {
    "plantas": {"model": Planta, "title": "Plantas", "fields": [("nombre","Nombre"),("especie","Especie"),("tipo_id","Tipo de planta"),("ubicacion_id","Ubicación"),("estado","Estado"),("descripcion","Descripción")], "selects": {"tipo_id": TipoPlanta, "ubicacion_id": Ubicacion}},
    "tipos-plantas": {"model": TipoPlanta, "title": "Tipos de plantas", "fields": [("nombre","Nombre"),("descripcion","Descripción")]},
    "ubicaciones": {"model": Ubicacion, "title": "Ubicaciones", "fields": [("nombre","Nombre"),("descripcion","Descripción")]},
    "tipos-cuidados": {"model": TipoCuidado, "title": "Tipos de cuidados", "fields": [("nombre","Nombre"),("descripcion","Descripción")]},
    "insumos": {"model": Insumo, "title": "Insumos", "fields": [("nombre","Nombre"),("descripcion","Descripción"),("cantidad","Cantidad"),("unidad","Unidad")]},
}

def admin_required():
    if not current_user.is_authenticated or not current_user.es_admin:
        abort(403)

@crud_bp.route("/<slug>")
@login_required
def listar(slug):
    cfg = CONFIG.get(slug)
    if not cfg: abort(404)
    return render_template("crud/list.html", slug=slug, cfg=cfg, items=cfg["model"].query.order_by(cfg["model"].id.desc()).all())

@crud_bp.route("/<slug>/nuevo", methods=["GET","POST"])
@login_required
def nuevo(slug):
    cfg = CONFIG.get(slug)
    if not cfg: abort(404)
    if request.method == "POST":
        obj = cfg["model"]()
        for key, label in cfg["fields"]:
            value = request.form.get(key, "").strip()
            if key in cfg.get("selects", {}):
                value = int(value) if value else None
            elif key == "cantidad":
                value = float(value or 0)
            elif value == "":
                value = None
            setattr(obj, key, value)
        db.session.add(obj)
        try:
            db.session.commit()
            flash("Registro guardado correctamente.", "success")
        except Exception:
            db.session.rollback()
            flash("No se pudo guardar. Verifique que los datos sean correctos y que no estén duplicados.", "danger")
            return render_template("crud/form.html", slug=slug, cfg=cfg, obj=None)
        return redirect(url_for("crud.listar", slug=slug))
    return render_template("crud/form.html", slug=slug, cfg=cfg, obj=None)

@crud_bp.route("/<slug>/<int:item_id>/editar", methods=["GET","POST"])
@login_required
def editar(slug, item_id):
    cfg = CONFIG.get(slug)
    if not cfg: abort(404)
    obj = db.session.get(cfg["model"], item_id)
    if not obj: abort(404)
    if request.method == "POST":
        for key, label in cfg["fields"]:
            value = request.form.get(key, "").strip()
            if key in cfg.get("selects", {}): value = int(value) if value else None
            elif key == "cantidad": value = float(value or 0)
            elif value == "": value = None
            setattr(obj, key, value)
        try:
            db.session.commit()
            flash("Registro actualizado correctamente.", "success")
        except Exception:
            db.session.rollback()
            flash("No se pudo actualizar. Revise los datos ingresados.", "danger")
            return render_template("crud/form.html", slug=slug, cfg=cfg, obj=obj)
        return redirect(url_for("crud.listar", slug=slug))
    return render_template("crud/form.html", slug=slug, cfg=cfg, obj=obj)

@crud_bp.route("/<slug>/<int:item_id>/eliminar", methods=["POST"])
@login_required
def eliminar(slug, item_id):
    cfg = CONFIG.get(slug)
    if not cfg: abort(404)
    obj = db.session.get(cfg["model"], item_id)
    if not obj: abort(404)
    try:
        db.session.delete(obj)
        db.session.commit()
        flash("Registro eliminado.", "success")
    except Exception:
        db.session.rollback()
        flash("No se puede eliminar porque tiene información relacionada.", "danger")
    return redirect(url_for("crud.listar", slug=slug))

@crud_bp.route("/responsables")
@login_required
def responsables():
    return render_template("crud/responsables.html", items=Responsable.query.all())

@crud_bp.route("/cuidados", methods=["GET","POST"])
@login_required
def cuidados():
    if request.method == "POST":
        registro = RegistroCuidado(
            planta_id=int(request.form["planta_id"]),
            tipo_cuidado_id=int(request.form["tipo_cuidado_id"]),
            responsable_id=int(request.form["responsable_id"]) if request.form.get("responsable_id") else None,
            fecha=date.fromisoformat(request.form["fecha"]),
            observaciones=request.form.get("observaciones")
        )
        db.session.add(registro); db.session.commit()
        flash("Cuidado registrado.", "success")
        return redirect(url_for("crud.cuidados"))
    return render_template("crud/cuidados.html", plantas=Planta.query.all(), tipos=TipoCuidado.query.all(),
                           responsables=Responsable.query.all(),
                           registros=RegistroCuidado.query.order_by(RegistroCuidado.fecha.desc()).all())

@crud_bp.route("/programaciones", methods=["GET","POST"])
@login_required
def programaciones():
    if request.method == "POST":
        p = Programacion(planta_id=int(request.form["planta_id"]),
                         tipo_cuidado_id=int(request.form["tipo_cuidado_id"]),
                         frecuencia=request.form["frecuencia"],
                         proxima_fecha=date.fromisoformat(request.form["proxima_fecha"]),
                         observaciones=request.form.get("observaciones"))
        db.session.add(p); db.session.commit()
        flash("Programación registrada.", "success")
        return redirect(url_for("crud.programaciones"))
    return render_template("crud/programaciones.html", plantas=Planta.query.all(), tipos=TipoCuidado.query.all(),
                           items=Programacion.query.order_by(Programacion.proxima_fecha).all())

@crud_bp.route("/asignaciones", methods=["GET","POST"])
@login_required
def asignaciones():
    if request.method == "POST":
        a=Asignacion(planta_id=int(request.form["planta_id"]), responsable_id=int(request.form["responsable_id"]))
        db.session.add(a); db.session.commit()
        flash("Responsable asignado.", "success")
        return redirect(url_for("crud.asignaciones"))
    return render_template("crud/asignaciones.html", plantas=Planta.query.all(), responsables=Responsable.query.all(), items=Asignacion.query.all())
