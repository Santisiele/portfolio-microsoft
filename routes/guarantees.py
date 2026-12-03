from flask import Blueprint, session, redirect, url_for, render_template

from modules.guarantees.service import build_guarantees
from presentation import format_ars
from core import record

bp = Blueprint("guarantees", __name__)


def _require_login():
    return None if session.get("user") else redirect(url_for("auth.login"))


def _amount_text(value):
    return format_ars(value) if value is not None else ""


@bp.route("/fianzas")
def index():
    guard = _require_login()
    if guard:
        return guard
    data = build_guarantees()
    for row in data.get("rows", []):
        if row["Monto"] is not None:
            row["monto_texto"] = format_ars(row["Monto"])
        else:
            row["monto_texto"] = "Sin monto" if row["tiene_fianza"] else ""
        row["cartera_texto"] = _amount_text(row["Cartera"])
        row["diferencia_texto"] = _amount_text(row["Diferencia"])
    for client in data.get("without_file", []):
        client["cartera_texto"] = format_ars(client["total"])
    record(empresas=len(data.get("rows", [])), con_fianza=data.get("count", 0),
           vencidas=data.get("expired", 0), sin_legajo=len(data.get("without_file", [])))
    return render_template("guarantees.html", data=data)
