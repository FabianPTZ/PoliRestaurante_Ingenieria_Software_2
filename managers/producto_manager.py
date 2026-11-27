from decimal import Decimal, InvalidOperation

from dao.producto_dao import ProductoDAO
from dao.categoria_dao import CategoriaDAO
from models.producto import Producto


class ProductoManager:

    @staticmethod
    def listar():
        return ProductoDAO.listar()

    @staticmethod
    def listar_categorias():
        return CategoriaDAO.listar()

    @staticmethod
    def validar(datos, id_producto=None):

        nombre = datos.get("nombre", "").strip()
        descripcion = datos.get("descripcion", "").strip()

        if not nombre:
            raise ValueError("El nombre es obligatorio.")

        if len(nombre) > 100:
            raise ValueError(
                "El nombre no puede superar 100 caracteres."
            )

        if len(descripcion) > 255:
            raise ValueError(
                "La descripción no puede superar 255 caracteres."
            )

        try:
            precio = Decimal(datos.get("precio", ""))

            if not precio.is_finite():
                raise ValueError("El precio no es válido.")

            if precio < 0 or precio > Decimal("99999999.99"):
                raise ValueError("El precio está fuera del rango permitido.")

            if precio != precio.quantize(Decimal("0.01")):
                raise ValueError("Utiliza máximo dos decimales.")

        except InvalidOperation:
            raise ValueError("El precio debe ser numérico.")

        try:
            disponibilidad = int(
                datos.get("disponibilidad", "")
            )

            id_categoria = int(
                datos.get("id_categoria", "")
            )

        except (ValueError, TypeError):
            raise ValueError(
                "Selecciona una categoría y disponibilidad válidas."
            )

        if disponibilidad not in (0, 1):
            raise ValueError("Disponibilidad inválida.")

        categorias = CategoriaDAO.listar()

        if not any(
            c.id_categoria == id_categoria
            for c in categorias
        ):
            raise ValueError("La categoría seleccionada no existe.")

        return Producto(
            id_producto=id_producto,
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            disponibilidad=disponibilidad,
            id_categoria=id_categoria
        )

    @staticmethod
    def crear(datos):
        producto = ProductoManager.validar(datos)
        ProductoDAO.crear(producto)

    @staticmethod
    def actualizar(id_producto, datos):
        producto = ProductoManager.validar(
            datos,
            id_producto
        )

        ProductoDAO.actualizar(producto)

    @staticmethod
    def eliminar(id_producto):
        ProductoDAO.eliminar(id_producto)