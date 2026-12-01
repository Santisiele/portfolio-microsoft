from flask import Blueprint, session, redirect, url_for, render_template

from modules.guarantees.service import build_guarantees
from presentation import format_ars
from core import record

bp = Blueprint("guarantees", __name__)


def _require_login():
    return None if session.get("user") else redirect(url_for("auth.login"))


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
            row["monto_texto"] = "Sin monto" if row["Fianza"] else ""
    record(empresas=len(data.get("rows", [])), con_fianza=data.get("count", 0),
           vencidas=data.get("expired", 0))
    return render_template("guarantees.html", data=data)
