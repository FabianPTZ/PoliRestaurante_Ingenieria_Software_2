from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from mysql.connector import Error, IntegrityError
from managers.producto_manager import ProductoManager


productos = Blueprint(
    "productos",
    __name__,
    url_prefix="/productos"
)


@productos.route("/")
def listar():

    return render_template(
        "modulos/productos.html",
        productos=ProductoManager.listar(),
        categorias=ProductoManager.listar_categorias()
    )


@productos.route("/crear", methods=["POST"])
def crear():

    try:
        ProductoManager.crear(request.form)

        flash(
            "Producto registrado correctamente.",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        flash("No se pudo registrar el producto.", "error")

    return redirect(url_for("productos.listar"))


@productos.route("/editar/<int:id_producto>", methods=["POST"])
def editar(id_producto):

    try:
        ProductoManager.actualizar(
            id_producto,
            request.form
        )

        flash(
            "Producto actualizado correctamente.",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        flash("No se pudo actualizar el producto.", "error")

    return redirect(url_for("productos.listar"))


@productos.route("/eliminar/<int:id_producto>", methods=["POST"])
def eliminar(id_producto):

    try:
        ProductoManager.eliminar(id_producto)

        flash(
            "Producto eliminado correctamente.",
            "success"
        )

    except IntegrityError:
        flash(
            "No puedes eliminar un producto relacionado "
            "con otros registros. Puedes desactivarlo.",
            "error"
        )

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        flash("No se pudo eliminar el producto.", "error")

    return redirect(url_for("productos.listar"))