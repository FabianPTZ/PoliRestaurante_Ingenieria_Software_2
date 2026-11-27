from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from managers.auth_manager import AuthManager


auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        rol = request.form.get("rol", "")
        usuario = request.form.get("usuario", "").strip()
        contrasena = request.form.get("contrasena", "")

        resultado = AuthManager.autenticar(
            rol,
            usuario,
            contrasena
        )

        if resultado:
            session.clear()
            session.permanent = True
            session["usuario"] = resultado

            return redirect(url_for("auth.dashboard"))

        flash("Credenciales incorrectas o usuario inactivo.")

    return render_template("login.html")


@auth.route("/dashboard")
def dashboard():

    if "usuario" not in session:
        return redirect(url_for("auth.login"))

    return render_template(
        "dashboard.html",
        usuario=session["usuario"]
    )


@auth.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("auth.login"))