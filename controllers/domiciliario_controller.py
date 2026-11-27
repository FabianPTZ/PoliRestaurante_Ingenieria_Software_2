
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from managers.domiciliario_manager import DomiciliarioManager


domiciliarios = Blueprint(
    "domiciliarios",
    __name__,
    url_prefix="/domiciliarios"
)


@domiciliarios.route("/", methods=["GET", "POST"])
def registrar():

    # Solo el administrador puede registrar domiciliarios
    if "usuario" not in session:
        return redirect(url_for("auth.login"))

    if session["usuario"].get("rol") != "administrador":
        flash("No tienes permiso para acceder a este módulo.", "error")
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":

        try:
            DomiciliarioManager.crear(request.form)

            flash(
                "Domiciliario registrado correctamente.",
                "success"
            )

            return redirect(url_for("domiciliarios.registrar"))

        except ValueError as error:
            flash(str(error), "error")

        except Exception:
            flash(
                "No se pudo registrar el domiciliario. "
                "Verifica que el documento y correo no estén duplicados.",
                "error"
            )

    return render_template(
    "domiciliarios.html",
    domiciliarios=DomiciliarioManager.listar()
)


