from dao.categoria_dao import CategoriaDAO
from models.categoria import Categoria


class CategoriaManager:

    @staticmethod
    def listar():
        return CategoriaDAO.listar()

    @staticmethod
    def validar_nombre(nombre):
        nombre = nombre.strip()

        if not nombre:
            raise ValueError(
                "El nombre de la categoría es obligatorio."
            )

        if len(nombre) > 100:
            raise ValueError(
                "El nombre no puede superar 100 caracteres."
            )

        return nombre

    @staticmethod
    def crear(nombre):
        nombre = CategoriaManager.validar_nombre(nombre)

        categoria = Categoria(
            id_categoria=None,
            nombre=nombre
        )

        CategoriaDAO.crear(categoria)

    @staticmethod
    def actualizar(id_categoria, nombre):
        nombre = CategoriaManager.validar_nombre(nombre)

        categoria = Categoria(
            id_categoria=id_categoria,
            nombre=nombre
        )

        CategoriaDAO.actualizar(categoria)

    @staticmethod
    def eliminar(id_categoria):
        CategoriaDAO.eliminar(id_categoria)