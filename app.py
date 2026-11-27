import os
from datetime import timedelta

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    session
)

from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
from mysql.connector import Error, IntegrityError

from controllers.auth_controller import auth
from controllers.domiciliario_controller import domiciliarios
from models.entidades import MODULOS
from managers.crud_manager import (
    CrudManager, anular_pago, consultar_recibo
)


load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=8)
app.config["SESSION_REFRESH_EACH_REQUEST"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

csrf = CSRFProtect(app)

app.register_blueprint(auth)
app.register_blueprint(domiciliarios)

# ==========================================
# DASHBOARD PRINCIPAL
# ==========================================

@app.route("/")
def inicio():
    if "usuario" not in session:
        return redirect(url_for("auth.login"))

    return redirect(url_for("auth.dashboard"))


# ==========================================
# VALIDACION DE MODULOS
# ==========================================

def obtener_modulo(tabla):
    if tabla not in MODULOS:
        abort(404)

    empleados = {
        "administrador", "cajero", "mesero",
        "cocina", "domiciliario"
    }

    if tabla in empleados:
        usuario = session.get("usuario", {})

        if usuario.get("rol") != "administrador":
            abort(403, description="Inicia sesión como administrador.")

    if tabla in ("pago", "recibo"):
        if session.get("usuario", {}).get("rol") not in (
            "administrador", "cajero"
        ):
            abort(403, description="Inicia sesión como administrador o cajero.")

    return MODULOS[tabla]


# ==========================================
# CONSULTAR REGISTROS
# ==========================================

@app.route("/modulo/<tabla>/")
def listar_registros(tabla):

    modulo = obtener_modulo(tabla)
    opciones = CrudManager.opciones(tabla)

    etiquetas = {
        campo: dict(valores)
        for campo, valores in opciones.items()
    }

    return render_template(
        "crud.html",
        tabla=tabla,
        modulo=modulo,
        registros=CrudManager.listar(tabla),
        opciones=opciones,
        etiquetas=etiquetas
    )


# ==========================================
# CREAR REGISTROS
# ==========================================

@app.route("/modulo/<tabla>/crear", methods=["POST"])
def crear_registro(tabla):

    obtener_modulo(tabla)

    try:
        CrudManager.crear(tabla, request.form)
        flash("Registro creado correctamente.", "success")

    except ValueError as error:
        flash(str(error), "error")

    except IntegrityError:
        flash("El registro está duplicado o contiene una relación inválida.", "error")

    except Error:
        app.logger.exception("Error al crear registro")
        flash("No se pudo crear el registro.", "error")

    return redirect(url_for("listar_registros", tabla=tabla))


# ==========================================
# EDITAR REGISTROS
# ==========================================

@app.route("/modulo/<tabla>/editar/<int:id_registro>", methods=["POST"])
def editar_registro(tabla, id_registro):

    obtener_modulo(tabla)

    try:
        filas = CrudManager.actualizar(
            tabla,
            id_registro,
            request.form
        )

        if filas:
            flash("Registro actualizado correctamente.", "success")
        else:
            flash("No hubo cambios o el registro no existe.", "error")

    except ValueError as error:
        flash(str(error), "error")

    except IntegrityError:
        flash("Los datos contienen una relación inválida o duplicada.", "error")

    except Error:
        app.logger.exception("Error al editar registro")
        flash("No se pudo actualizar el registro.", "error")

    return redirect(url_for("listar_registros", tabla=tabla))


# ==========================================
# ELIMINAR REGISTROS
# ==========================================

@app.route("/modulo/<tabla>/eliminar/<int:id_registro>", methods=["POST"])
def eliminar_registro(tabla, id_registro):

    obtener_modulo(tabla)

    try:
        CrudManager.eliminar(tabla, id_registro)
        flash("Registro eliminado correctamente.", "success")

    except ValueError as error:
        flash(str(error), "error")

    except IntegrityError:
        flash("No puedes eliminar un registro relacionado con otros datos.", "error")

    except Error:
        app.logger.exception("Error al eliminar registro")
        flash("No se pudo eliminar el registro.", "error")

    return redirect(url_for("listar_registros", tabla=tabla))


# ==========================================
# COMPATIBILIDAD CON LAS RUTAS ANTERIORES
# ==========================================

@app.route("/categorias/")
def categorias_anterior():
    return redirect(url_for("listar_registros", tabla="categoria"))


@app.route("/productos/")
def productos_anterior():
    return redirect(url_for("listar_registros", tabla="producto"))


# ==========================================
# INICIAR SERVIDOR
# ==========================================



# ==========================================
# PAGOS Y RECIBOS
# ==========================================

@app.route("/pagos/anular/<int:id_pago>", methods=["POST"])
def anular_registro_pago(id_pago):

    obtener_modulo("pago")

    try:
        anular_pago(id_pago, request.form)
        flash("Pago anulado correctamente.", "success")

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        app.logger.exception("Error al anular pago")
        flash("No se pudo anular el pago.", "error")

    return redirect(url_for("listar_registros", tabla="pago"))


@app.route("/recibos/<int:id_recibo>")
def ver_recibo(id_recibo):

    obtener_modulo("recibo")

    recibo, detalles = consultar_recibo(id_recibo)

    if recibo is None:
        abort(404)

    return render_template(
        "recibo.html",
        recibo=recibo,
        detalles=detalles
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )