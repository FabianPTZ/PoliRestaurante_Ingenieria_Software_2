from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from mysql.connector import Error, IntegrityError
from managers.categoria_manager import CategoriaManager


categorias = Blueprint(
    "categorias",
    __name__,
    url_prefix="/categorias"
)


@categorias.route("/")
def listar():

    registros = CategoriaManager.listar()

    return render_template(
        "modulos/categorias.html",
        categorias=registros
    )


@categorias.route("/crear", methods=["POST"])
def crear():

    try:
        nombre = request.form.get("nombre", "")

        CategoriaManager.crear(nombre)

        flash("Categoría registrada correctamente.", "success")

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        flash("No se pudo registrar la categoría.", "error")

    return redirect(url_for("categorias.listar"))


@categorias.route("/editar/<int:id_categoria>", methods=["POST"])
def editar(id_categoria):

    try:
        nombre = request.form.get("nombre", "")

        CategoriaManager.actualizar(
            id_categoria,
            nombre
        )

        flash("Categoría actualizada correctamente.", "success")

    except ValueError as error:
        flash(str(error), "error")

    except Error:
        flash("No se pudo actualizar la categoría.", "error")

    return redirect(url_for("categorias.listar"))


@categorias.route("/eliminar/<int:id_categoria>", methods=["POST"])
def eliminar(id_categoria):

    try:
        CategoriaManager.eliminar(id_categoria)

        flash("Categoría eliminada correctamente.", "success")

    except IntegrityError:
        flash(
            "No se puede eliminar una categoría "
            "que tiene registros relacionados.",
            "error"
        )

    except Error:
        flash("No se pudo eliminar la categoría.", "error")

    return redirect(url_for("categorias.listar"))