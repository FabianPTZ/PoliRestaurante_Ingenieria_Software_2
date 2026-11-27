import re
from datetime import datetime
import bcrypt
from decimal import Decimal, InvalidOperation

from dao.crud_dao import CrudDAO
from models.entidades import MODULOS


class CrudManager:

    @staticmethod
    def listar(tabla):
        return CrudDAO.listar(tabla)

    @staticmethod
    def opciones(tabla):
        resultado = {}

        for campo, config in MODULOS[tabla]["campos"].items():

            if "relacion" in config:
                relacionada = config["relacion"]
                pk = MODULOS[relacionada]["pk"]

                resultado[campo] = [
                    (
                        fila[pk],
                        f"Mesa {fila['numero']}"
                        if relacionada == "mesa"
                        else fila["nombre_insumo"]
                        if relacionada == "inventario"
                        else f"Compra {fila['id_compra']} - {fila['nombre_proveedor']}"
                        if relacionada == "compra"
                        else f"Pedido #{fila['id_pedido']} - {fila['estado']}"
                        if relacionada == "pedido"
                        else f"Pago #{fila['id_pago']} - {fila['estado']}"
                        if relacionada == "pago"
                        else fila["nombre"]
                    )
                    for fila in CrudDAO.listar(relacionada)
                ]

            elif "opciones" in config:
                resultado[campo] = config["opciones"]

        return resultado

    @classmethod
    def validar(cls, tabla, formulario, editando=False):
        datos = {}
        opciones = cls.opciones(tabla)

        for campo, config in MODULOS[tabla]["campos"].items():

            if config.get("calculado"):
                continue

            valor = formulario.get(campo, "").strip()
            etiqueta = config["label"]

            if config["tipo"] == "password":
                contrasena = formulario.get(campo, "")

                if not contrasena and editando:
                    continue

                if len(contrasena) < 8:
                    raise ValueError(
                        "La contraseña debe tener mínimo 8 caracteres."
                    )

                if len(contrasena.encode("utf-8")) > 72:
                    raise ValueError(
                        "La contraseña supera el límite de bcrypt."
                    )

                datos[campo] = bcrypt.hashpw(
                    contrasena.encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8")

                continue

            if not valor:
                if config.get("required"):
                    raise ValueError(
                        f"{etiqueta} es obligatorio."
                    )

                datos[campo] = None
                continue

            if config["tipo"] in ("text", "textarea"):
                if len(valor) > config.get("max", 255):
                    raise ValueError(
                        f"{etiqueta} supera el límite permitido."
                    )

            elif config["tipo"] == "integer":
                try:
                    valor = int(valor)

                    if valor <= 0 or valor > 2147483647:
                        raise ValueError()

                except ValueError:
                    raise ValueError(
                        f"{etiqueta} debe ser un entero positivo."
                    )

            elif config["tipo"] == "email":
                if len(valor) > config.get("max", 100):
                    raise ValueError("Correo demasiado largo.")

                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+", valor
                ):
                    raise ValueError("Correo electrónico inválido.")

            elif config["tipo"] == "datetime-local":
                try:
                    valor = datetime.fromisoformat(valor)

                    if valor.tzinfo is not None:
                        raise ValueError()

                except ValueError:
                    raise ValueError("Fecha y hora inválidas.")

            elif config["tipo"] == "number":
                try:
                    valor = Decimal(valor)

                    if not valor.is_finite():
                        raise ValueError("Número inválido.")

                    if valor < 0 or valor > Decimal("99999999.99"):
                        raise ValueError(
                            "El precio está fuera del rango permitido."
                        )

                    if valor != valor.quantize(Decimal("0.01")):
                        raise ValueError(
                            "Utiliza máximo dos decimales."
                        )

                except InvalidOperation:
                    raise ValueError("El precio debe ser numérico.")

            elif config["tipo"] == "select":
                permitidos = {
                    str(id_opcion): id_opcion
                    for id_opcion, nombre in opciones[campo]
                }

                if valor not in permitidos:
                    raise ValueError(
                        f"Selecciona una opción válida en {etiqueta}."
                    )

                valor = permitidos[valor]

            datos[campo] = valor

        if tabla == "domiciliario":

            if datos["tipo_vehiculo"] == "Bicicleta":
                datos["placa"] = None

            elif datos["tipo_vehiculo"] == "Moto":
                if not datos.get("placa"):
                    raise ValueError(
                        "La placa es obligatoria para motos."
                    )

                datos["placa"] = datos["placa"].upper()

        return datos

    @classmethod
    def crear(cls, tabla, formulario):
        if tabla == "pago":
            return registrar_pago(formulario)

        if tabla == "recibo":
            raise ValueError("El recibo se genera automáticamente.")

        datos = cls.validar(tabla, formulario)
        if tabla in TABLAS_INVENTARIO:
            return gestionar_inventario(tabla, "crear", datos)

        if tabla in TABLAS_PEDIDOS:
            return gestionar_pedidos(tabla, "crear", datos)

        return CrudDAO.crear(tabla, datos)

    @classmethod
    def actualizar(cls, tabla, id_registro, formulario):
        if tabla in ("pago", "recibo"):
            raise ValueError("El registro no se puede editar.")

        datos = cls.validar(
            tabla, formulario, editando=True
        )
        if tabla in TABLAS_INVENTARIO:
            return gestionar_inventario(
                tabla, "editar", datos, id_registro
            )

        if tabla in TABLAS_PEDIDOS:
            return gestionar_pedidos(
                tabla, "editar", datos, id_registro
            )

        return CrudDAO.actualizar(tabla, id_registro, datos)

    @staticmethod
    def eliminar(tabla, id_registro):
        if tabla in ("pago", "recibo"):
            raise ValueError("El registro no se puede eliminar.")

        if tabla in TABLAS_INVENTARIO:
            return gestionar_inventario(
                tabla, "eliminar", {}, id_registro
            )

        if tabla in TABLAS_PEDIDOS:
            return gestionar_pedidos(
                tabla, "eliminar", {}, id_registro
            )

        if CrudDAO.eliminar(tabla, id_registro) == 0:
            raise ValueError("El registro no existe.")

# ==========================================
# OPERACIONES TRANSACCIONALES
# ==========================================

from config.conexion import obtener_conexion
from flask import session

TABLAS_INVENTARIO = {
    "inventario",
    "movimiento_inventario",
    "compra",
    "detalle_compra"
}


def gestionar_inventario(tabla, accion, datos, id_registro=None):

    usuario = session.get("usuario", {})

    if usuario.get("rol") != "administrador":
        raise ValueError("Debes iniciar sesión como administrador.")

    id_admin = usuario["id_usuario"]

    conexion = obtener_conexion()
    cursor = None

    try:
        conexion.start_transaction(isolation_level="READ COMMITTED")
        cursor = conexion.cursor(dictionary=True)

        def consultar(sql, parametros=()):
            cursor.execute(sql, parametros)
            return cursor.fetchall()

        def obtener(sql, parametros=()):
            filas = consultar(sql, parametros)

            if not filas:
                raise ValueError("El registro no existe.")

            return filas[0]

        def insertar(nombre_tabla, valores):
            campos = list(valores)
            marcas = ", ".join(["%s"] * len(campos))

            cursor.execute(
                f"INSERT INTO {nombre_tabla} "
                f"({', '.join(campos)}) VALUES ({marcas})",
                tuple(valores[c] for c in campos)
            )

            return cursor.lastrowid

        def actualizar(nombre_tabla, identificador, valores):
            pk = MODULOS[nombre_tabla]["pk"]

            asignaciones = ", ".join(
                f"{campo} = %s" for campo in valores
            )

            cursor.execute(
                f"UPDATE {nombre_tabla} SET {asignaciones} "
                f"WHERE {pk} = %s",
                tuple(valores.values()) + (identificador,)
            )

        def eliminar(nombre_tabla, identificador):
            pk = MODULOS[nombre_tabla]["pk"]

            cursor.execute(
                f"DELETE FROM {nombre_tabla} WHERE {pk} = %s",
                (identificador,)
            )

        def bloquear_compra(id_compra):
            compra = obtener(
                "SELECT * FROM compra "
                "WHERE id_compra = %s FOR UPDATE",
                (id_compra,)
            )

            if compra["estado"] != "Pendiente":
                raise ValueError(
                    "Solo se pueden modificar compras pendientes."
                )

            return compra

        def recalcular_compra(id_compra):
            fila = obtener(
                "SELECT COALESCE(SUM(subtotal), 0) AS total "
                "FROM detalle_compra WHERE id_compra = %s",
                (id_compra,)
            )

            if fila["total"] > Decimal("9999999999.99"):
                raise ValueError("El total supera el límite permitido.")

            actualizar(
                "compra", id_compra,
                {"total": fila["total"]}
            )

        def registrar_movimiento(id_insumo, tipo, cantidad, motivo):

            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor que cero.")

            insumo = obtener(
                "SELECT cantidad FROM inventario "
                "WHERE id_inventario = %s FOR UPDATE",
                (id_insumo,)
            )

            actual = insumo["cantidad"]

            nueva = (
                actual + cantidad
                if tipo == "Entrada"
                else actual - cantidad
            )

            if nueva < 0:
                raise ValueError("Stock insuficiente.")

            if nueva > Decimal("99999999.99"):
                raise ValueError("Se supera el límite de existencias.")

            actualizar(
                "inventario", id_insumo,
                {"cantidad": nueva}
            )

            insertar("movimiento_inventario", {
                "id_inventario": id_insumo,
                "tipo_movimiento": tipo,
                "cantidad": cantidad,
                "motivo": motivo,
                "id_administrador": id_admin
            })

        # INVENTARIO

        if tabla == "inventario":

            if accion == "crear":
                datos["cantidad"] = Decimal("0")
                insertar(tabla, datos)

            elif accion == "editar":
                insumo = obtener(
                    "SELECT * FROM inventario "
                    "WHERE id_inventario = %s FOR UPDATE",
                    (id_registro,)
                )

                if datos["unidad_medida"] != insumo["unidad_medida"]:
                    movimientos = consultar(
                        "SELECT id_movimiento "
                        "FROM movimiento_inventario "
                        "WHERE id_inventario = %s LIMIT 1",
                        (id_registro,)
                    )

                    if movimientos or insumo["cantidad"] != 0:
                        raise ValueError(
                            "No puedes cambiar la unidad de un "
                            "insumo con existencias o movimientos."
                        )

                actualizar(tabla, id_registro, datos)

            else:
                insumo = obtener(
                    "SELECT cantidad FROM inventario "
                    "WHERE id_inventario = %s FOR UPDATE",
                    (id_registro,)
                )

                if insumo["cantidad"] != 0:
                    raise ValueError(
                        "No puedes eliminar un insumo con existencias."
                    )

                eliminar(tabla, id_registro)

        # MOVIMIENTOS

        elif tabla == "movimiento_inventario":

            if accion != "crear":
                raise ValueError(
                    "Los movimientos no se editan ni se eliminan."
                )

            registrar_movimiento(
                datos["id_inventario"],
                datos["tipo_movimiento"],
                datos["cantidad"],
                datos["motivo"]
            )

        # COMPRAS

        elif tabla == "compra":

            if accion == "crear":

                if datos["estado"] != "Pendiente":
                    raise ValueError(
                        "Las compras deben comenzar como pendientes."
                    )

                datos["id_administrador"] = id_admin
                datos["total"] = Decimal("0")

                insertar(tabla, datos)

            elif accion == "editar":

                bloquear_compra(id_registro)

                datos.pop("id_administrador", None)

                if datos["estado"] == "Confirmada":

                    detalles = consultar(
                        "SELECT * FROM detalle_compra "
                        "WHERE id_compra = %s "
                        "ORDER BY id_inventario FOR UPDATE",
                        (id_registro,)
                    )

                    if not detalles:
                        raise ValueError(
                            "Agrega los detalles antes de confirmar."
                        )

                    for detalle in detalles:
                        registrar_movimiento(
                            detalle["id_inventario"],
                            "Entrada",
                            detalle["cantidad"],
                            f"Compra #{id_registro}"
                        )

                    recalcular_compra(id_registro)

                actualizar(tabla, id_registro, datos)

            else:
                bloquear_compra(id_registro)
                eliminar(tabla, id_registro)

        # DETALLES DE COMPRA

        elif tabla == "detalle_compra":

            if accion == "crear":

                bloquear_compra(datos["id_compra"])

                if datos["cantidad"] <= 0:
                    raise ValueError(
                        "La cantidad debe ser mayor que cero."
                    )

                insertar(tabla, datos)
                recalcular_compra(datos["id_compra"])

            else:

                detalle = obtener(
                    "SELECT * FROM detalle_compra "
                    "WHERE id_detalle_compra = %s",
                    (id_registro,)
                )

                id_compra = detalle["id_compra"]
                bloquear_compra(id_compra)

                obtener(
                    "SELECT id_detalle_compra FROM detalle_compra "
                    "WHERE id_detalle_compra = %s FOR UPDATE",
                    (id_registro,)
                )

                if accion == "editar":

                    if datos["id_compra"] != id_compra:
                        raise ValueError(
                            "No puedes trasladar un detalle a otra compra."
                        )

                    if datos["cantidad"] <= 0:
                        raise ValueError(
                            "La cantidad debe ser mayor que cero."
                        )

                    actualizar(tabla, id_registro, datos)

                else:
                    eliminar(tabla, id_registro)

                recalcular_compra(id_compra)

        conexion.commit()
        return 1

    except Exception:
        conexion.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# GESTION TRANSACCIONAL DE PEDIDOS
# ==========================================

TABLAS_PEDIDOS = {
    "pedido",
    "detalle_pedido",
    "historial_estado",
    "domicilio"
}


def gestionar_pedidos(tabla, accion, datos, id_registro=None):

    usuario = session.get("usuario", {})
    rol = usuario.get("rol")

    if rol != "administrador":
        raise ValueError(
            "Debes iniciar sesión como administrador."
        )

    id_usuario = usuario["id_usuario"]

    if tabla == "historial_estado":
        raise ValueError(
            "El historial se genera automáticamente."
        )

    conexion = obtener_conexion()
    cursor = None

    try:
        conexion.start_transaction(isolation_level="READ COMMITTED")
        cursor = conexion.cursor(dictionary=True)

        def consultar(sql, parametros=()):
            cursor.execute(sql, parametros)
            return cursor.fetchall()

        def obtener(sql, parametros=()):
            filas = consultar(sql, parametros)

            if not filas:
                raise ValueError("El registro no existe.")

            return filas[0]

        def insertar(nombre_tabla, valores):
            campos = list(valores)
            marcas = ", ".join(["%s"] * len(campos))

            cursor.execute(
                f"INSERT INTO {nombre_tabla} "
                f"({', '.join(campos)}) VALUES ({marcas})",
                tuple(valores.values())
            )

            return cursor.lastrowid

        def actualizar(nombre_tabla, identificador, valores):
            pk = MODULOS[nombre_tabla]["pk"]

            asignaciones = ", ".join(
                f"{campo} = %s" for campo in valores
            )

            cursor.execute(
                f"UPDATE {nombre_tabla} SET {asignaciones} "
                f"WHERE {pk} = %s",
                tuple(valores.values()) + (identificador,)
            )

        def eliminar(nombre_tabla, identificador):
            pk = MODULOS[nombre_tabla]["pk"]

            cursor.execute(
                f"DELETE FROM {nombre_tabla} WHERE {pk} = %s",
                (identificador,)
            )

        def obtener_pedido(identificador):
            return obtener(
                "SELECT * FROM pedido "
                "WHERE id_pedido = %s FOR UPDATE",
                (identificador,)
            )

        def registrar_historial(identificador, anterior, nuevo):
            insertar("historial_estado", {
                "id_pedido": identificador,
                "estado_anterior": anterior,
                "estado": nuevo,
                "rol_usuario_cambio": rol,
                "id_usuario_cambio": id_usuario
            })

        def recalcular_total(identificador):
            fila = obtener(
                "SELECT COALESCE("
                "SUM(cantidad * precio_unitario), 0"
                ") AS total FROM detalle_pedido "
                "WHERE id_pedido = %s",
                (identificador,)
            )

            if fila["total"] > Decimal("9999999999.99"):
                raise ValueError("Total fuera del rango permitido.")

            actualizar("pedido", identificador, {
                "total": fila["total"]
            })

        def ocupar_mesa(id_mesa):
            mesa = obtener(
                "SELECT * FROM mesa "
                "WHERE id_mesa = %s FOR UPDATE",
                (id_mesa,)
            )

            if mesa["estado"] != "Libre":
                raise ValueError("La mesa no está disponible.")

            actualizar("mesa", id_mesa, {
                "estado": "Ocupada"
            })

        def validar_tipo(datos):
            tipo = datos["tipo_pedido"]

            if tipo == "MESA":
                if not datos.get("id_mesa"):
                    raise ValueError("Selecciona una mesa.")

                datos["direccion_entrega"] = None

            elif tipo == "DOMICILIO":
                if not datos.get("direccion_entrega"):
                    raise ValueError(
                        "Ingresa la dirección de entrega."
                    )

                datos["id_mesa"] = None

            else:
                datos["id_mesa"] = None
                datos["direccion_entrega"] = None

        def validar_mesero(identificador):
            mesero = obtener(
                "SELECT estado FROM mesero "
                "WHERE id_mesero = %s",
                (identificador,)
            )

            if mesero["estado"] != 1:
                raise ValueError("El mesero está inactivo.")

        def cambiar_estado(pedido, nuevo, desde_domicilio=False):

            anterior = pedido["estado"]

            if anterior == nuevo:
                return

            transiciones = {
                "Pendiente": "En preparación",
                "En preparación": "Listo",
                "Listo": "Entregado"
            }

            if transiciones.get(anterior) != nuevo:
                raise ValueError(
                    "No se permite ese cambio de estado."
                )

            if anterior == "Pendiente":
                detalles = consultar(
                    "SELECT id_detalle FROM detalle_pedido "
                    "WHERE id_pedido = %s LIMIT 1",
                    (pedido["id_pedido"],)
                )

                if not detalles:
                    raise ValueError(
                        "Agrega productos antes de preparar el pedido."
                    )

            if (
                nuevo == "Entregado"
                and pedido["tipo_pedido"] == "DOMICILIO"
                and not desde_domicilio
            ):
                raise ValueError(
                    "Finaliza la entrega desde Domicilios."
                )

            actualizar("pedido", pedido["id_pedido"], {
                "estado": nuevo
            })

            registrar_historial(
                pedido["id_pedido"], anterior, nuevo
            )

        # ==================================
        # PEDIDOS
        # ==================================

        if tabla == "pedido":

            if accion == "crear":

                validar_tipo(datos)
                validar_mesero(datos["id_mesero"])

                if datos["estado"] != "Pendiente":
                    raise ValueError(
                        "El pedido debe comenzar como pendiente."
                    )

                if datos["id_mesa"]:
                    ocupar_mesa(datos["id_mesa"])

                datos["total"] = Decimal("0")

                identificador = insertar("pedido", datos)

                registrar_historial(
                    identificador, None, "Pendiente"
                )

            elif accion == "editar":

                pedido = obtener_pedido(id_registro)
                validar_tipo(datos)

                if pedido["estado"] == "Entregado":
                    raise ValueError(
                        "El pedido ya fue entregado."
                    )

                for campo in (
                    "tipo_pedido",
                    "id_mesa",
                    "id_mesero"
                ):
                    if datos[campo] != pedido[campo]:
                        raise ValueError(
                            "No puedes cambiar el tipo, "
                            "la mesa ni el mesero del pedido."
                        )

                nuevo = datos.pop("estado")

                if pedido["estado"] == "Pendiente":
                    actualizar("pedido", id_registro, datos)

                cambiar_estado(pedido, nuevo)

            else:
                raise ValueError(
                    "Los pedidos no se eliminan para conservar "
                    "su historial."
                )

        # ==================================
        # DETALLES DE PEDIDO
        # ==================================

        elif tabla == "detalle_pedido":

            if accion == "crear":
                id_pedido = datos["id_pedido"]

            else:
                detalle = obtener(
                    "SELECT * FROM detalle_pedido "
                    "WHERE id_detalle = %s",
                    (id_registro,)
                )

                id_pedido = detalle["id_pedido"]

            pedido = obtener_pedido(id_pedido)

            if pedido["estado"] != "Pendiente":
                raise ValueError(
                    "Solo puedes modificar pedidos pendientes."
                )

            if accion != "crear":
                detalle = obtener(
                    "SELECT * FROM detalle_pedido "
                    "WHERE id_detalle = %s FOR UPDATE",
                    (id_registro,)
                )

            if accion in ("crear", "editar"):

                if datos["id_pedido"] != id_pedido:
                    raise ValueError(
                        "No puedes trasladar el detalle a otro pedido."
                    )

                producto = obtener(
                    "SELECT precio, disponibilidad FROM producto "
                    "WHERE id_producto = %s FOR UPDATE",
                    (datos["id_producto"],)
                )

                if producto["disponibilidad"] != 1:
                    raise ValueError(
                        "El producto no está disponible."
                    )

                if (
                    accion == "editar"
                    and datos["id_producto"] == detalle["id_producto"]
                ):
                    datos["precio_unitario"] = detalle["precio_unitario"]

                else:
                    datos["precio_unitario"] = producto["precio"]

                if accion == "crear":
                    insertar(tabla, datos)

                else:
                    actualizar(tabla, id_registro, datos)

            else:
                eliminar(tabla, id_registro)

            recalcular_total(id_pedido)

        # ==================================
        # DOMICILIOS
        # ==================================

        elif tabla == "domicilio":

            if accion == "crear":

                pedido = obtener_pedido(datos["id_pedido"])

                if pedido["tipo_pedido"] != "DOMICILIO":
                    raise ValueError(
                        "Selecciona un pedido de tipo domicilio."
                    )

                if pedido["estado"] == "Entregado":
                    raise ValueError("El pedido ya fue entregado.")

                if datos["estado"] != "Pendiente":
                    raise ValueError(
                        "El domicilio debe comenzar como pendiente."
                    )

                datos["id_domiciliario"] = None

                insertar(tabla, datos)

            elif accion == "editar":

                referencia = obtener(
                    "SELECT id_pedido FROM domicilio "
                    "WHERE id_domicilio = %s",
                    (id_registro,)
                )

                pedido = obtener_pedido(referencia["id_pedido"])

                domicilio = obtener(
                    "SELECT * FROM domicilio "
                    "WHERE id_domicilio = %s FOR UPDATE",
                    (id_registro,)
                )

                anterior = domicilio["estado"]
                nuevo = datos["estado"]

                if anterior == "Entregado":
                    raise ValueError(
                        "El domicilio ya fue entregado."
                    )

                if datos["id_pedido"] != domicilio["id_pedido"]:
                    raise ValueError(
                        "No puedes cambiar el pedido asociado."
                    )

                transiciones = {
                    "Pendiente": "Asignado",
                    "Asignado": "En camino",
                    "En camino": "Entregado"
                }

                if (
                    nuevo != anterior
                    and transiciones.get(anterior) != nuevo
                ):
                    raise ValueError(
                        "Cambio de estado no permitido."
                    )

                if anterior != "Pendiente":
                    for campo in (
                        "id_cliente",
                        "id_domiciliario",
                        "costo_envio"
                    ):
                        if datos[campo] != domicilio[campo]:
                            raise ValueError(
                                "No puedes cambiar los datos "
                                "de un domicilio asignado."
                            )

                if anterior == "Pendiente" and nuevo == "Pendiente":
                    datos["id_domiciliario"] = None

                if anterior == "Pendiente" and nuevo == "Asignado":

                    if not datos.get("id_domiciliario"):
                        raise ValueError(
                            "Selecciona un domiciliario."
                        )

                    repartidor = obtener(
                        "SELECT * FROM domiciliario "
                        "WHERE id_domiciliario = %s FOR UPDATE",
                        (datos["id_domiciliario"],)
                    )

                    if (
                        repartidor["estado"] != 1
                        or repartidor["disponibilidad"] != "Disponible"
                    ):
                        raise ValueError(
                            "El domiciliario no está disponible."
                        )

                    actualizar(
                        "domiciliario",
                        datos["id_domiciliario"],
                        {"disponibilidad": "Ocupado"}
                    )

                    datos["fecha_asignacion"] = datetime.now()

                if anterior == "Asignado" and nuevo == "En camino":

                    if pedido["estado"] != "Listo":
                        raise ValueError(
                            "El pedido todavía no está listo."
                        )

                    datos["fecha_salida"] = datetime.now()

                if anterior == "En camino" and nuevo == "Entregado":

                    cambiar_estado(
                        pedido, "Entregado",
                        desde_domicilio=True
                    )

                    datos["fecha_entrega"] = datetime.now()

                    actualizar(
                        "domiciliario",
                        domicilio["id_domiciliario"],
                        {"disponibilidad": "Disponible"}
                    )

                actualizar(tabla, id_registro, datos)

            else:
                raise ValueError(
                    "Los domicilios no se eliminan."
                )

        conexion.commit()
        return 1

    except Exception:
        conexion.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# GESTION DE PAGOS
# ==========================================

def validar_cajero(cursor, formulario):

    usuario = session.get("usuario", {})
    rol = usuario.get("rol")

    if rol not in ("administrador", "cajero"):
        raise ValueError("No tienes permiso para gestionar pagos.")

    try:
        id_cajero = (
            usuario["id_usuario"]
            if rol == "cajero"
            else int(formulario.get("id_cajero", ""))
        )

    except (ValueError, TypeError):
        raise ValueError("Selecciona un cajero válido.")

    cursor.execute(
        "SELECT estado FROM cajero WHERE id_cajero = %s",
        (id_cajero,)
    )

    cajero = cursor.fetchone()

    if not cajero or cajero["estado"] != 1:
        raise ValueError("El cajero no está activo.")

    return id_cajero


def validar_dinero(valor):

    try:
        monto = Decimal(valor)

        if not monto.is_finite():
            raise ValueError()

        if monto < 0 or monto > Decimal("99999999.99"):
            raise ValueError()

        if monto != monto.quantize(Decimal("0.01")):
            raise ValueError()

        return monto

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Ingresa un monto válido.")


def registrar_pago(formulario):

    datos = CrudManager.validar("pago", formulario)

    conexion = obtener_conexion()
    cursor = None

    try:
        conexion.start_transaction(
            isolation_level="READ COMMITTED"
        )

        cursor = conexion.cursor(dictionary=True)

        id_cajero = validar_cajero(cursor, formulario)
        id_pedido = datos["id_pedido"]

        cursor.execute(
            "SELECT * FROM pedido "
            "WHERE id_pedido = %s FOR UPDATE",
            (id_pedido,)
        )

        pedido = cursor.fetchone()

        if not pedido:
            raise ValueError("El pedido no existe.")

        if pedido["estado"] != "Entregado":
            raise ValueError("El pedido todavía no está entregado.")

        cursor.execute(
            "SELECT id_pago FROM pago "
            "WHERE id_pedido = %s AND estado = 'Registrado'",
            (id_pedido,)
        )

        if cursor.fetchone():
            raise ValueError("Este pedido ya tiene un pago registrado.")

        cursor.execute(
            "SELECT COUNT(*) AS cantidad, "
            "COALESCE(SUM(cantidad * precio_unitario), 0) AS total "
            "FROM detalle_pedido WHERE id_pedido = %s",
            (id_pedido,)
        )

        detalle = cursor.fetchone()

        if detalle["cantidad"] == 0:
            raise ValueError("El pedido no contiene productos.")

        total = detalle["total"]

        if pedido["tipo_pedido"] == "DOMICILIO":

            cursor.execute(
                "SELECT costo_envio, estado FROM domicilio "
                "WHERE id_pedido = %s FOR UPDATE",
                (id_pedido,)
            )

            domicilio = cursor.fetchone()

            if not domicilio or domicilio["estado"] != "Entregado":
                raise ValueError("El domicilio no está entregado.")

            total += domicilio["costo_envio"]

        if total <= 0 or total > Decimal("99999999.99"):
            raise ValueError("El total del pago no es válido.")

        metodo = datos["metodo_pago"]

        recibido = None
        cambio = Decimal("0")
        aprobacion = None
        referencia = None

        if metodo == "Efectivo":

            recibido = validar_dinero(
                formulario.get("monto_recibido", "")
            )

            if recibido < total:
                raise ValueError("El efectivo recibido es insuficiente.")

            cambio = recibido - total

        elif metodo == "Tarjeta":

            aprobacion = datos["numero_aprobacion"]

            if not aprobacion:
                raise ValueError("Ingresa el número de aprobación.")

        elif metodo == "Transferencia":

            referencia = datos["referencia_transferencia"]

            if not referencia:
                raise ValueError("Ingresa la referencia de transferencia.")

        cursor.execute(
            """
            INSERT INTO pago (
                id_pedido, id_cajero, metodo_pago,
                monto, numero_aprobacion,
                referencia_transferencia, estado
            )
            VALUES (%s, %s, %s, %s, %s, %s, 'Registrado')
            """,
            (
                id_pedido, id_cajero, metodo,
                total, aprobacion, referencia
            )
        )

        id_pago = cursor.lastrowid

        numero_recibo = f"REC-{id_pago:08d}"

        cursor.execute(
            """
            INSERT INTO recibo (
                id_pago, numero_recibo,
                monto_recibido, cambio
            )
            VALUES (%s, %s, %s, %s)
            """,
            (id_pago, numero_recibo, recibido, cambio)
        )

        if pedido["id_mesa"]:

            cursor.execute(
                "SELECT estado FROM mesa "
                "WHERE id_mesa = %s FOR UPDATE",
                (pedido["id_mesa"],)
            )

            mesa = cursor.fetchone()

            cursor.execute(
                """
                SELECT COUNT(*) AS pendientes
                FROM pedido p
                WHERE p.id_mesa = %s
                  AND p.id_pedido <> %s
                  AND NOT EXISTS (
                      SELECT 1 FROM pago g
                      WHERE g.id_pedido = p.id_pedido
                        AND g.estado = 'Registrado'
                  )
                """,
                (pedido["id_mesa"], id_pedido)
            )

            pendientes = cursor.fetchone()["pendientes"]

            if mesa["estado"] == "Ocupada" and pendientes == 0:
                cursor.execute(
                    "UPDATE mesa SET estado = 'Libre' "
                    "WHERE id_mesa = %s",
                    (pedido["id_mesa"],)
                )

        conexion.commit()
        return 1

    except Exception:
        conexion.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


def anular_pago(id_pago, formulario):

    motivo = formulario.get("motivo_anulacion", "").strip()

    if not motivo or len(motivo) > 255:
        raise ValueError(
            "Ingresa un motivo de anulación de máximo 255 caracteres."
        )

    conexion = obtener_conexion()
    cursor = None

    try:
        conexion.start_transaction(
            isolation_level="READ COMMITTED"
        )

        cursor = conexion.cursor(dictionary=True)

        id_cajero = validar_cajero(cursor, formulario)

        cursor.execute(
            "SELECT id_pedido FROM pago WHERE id_pago = %s",
            (id_pago,)
        )

        referencia = cursor.fetchone()

        if not referencia:
            raise ValueError("El pago no existe.")

        cursor.execute(
            "SELECT id_pedido FROM pedido "
            "WHERE id_pedido = %s FOR UPDATE",
            (referencia["id_pedido"],)
        )

        cursor.fetchone()

        cursor.execute(
            "SELECT estado FROM pago "
            "WHERE id_pago = %s FOR UPDATE",
            (id_pago,)
        )

        pago = cursor.fetchone()

        if pago["estado"] != "Registrado":
            raise ValueError("El pago ya fue anulado.")

        cursor.execute(
            """
            UPDATE pago
            SET estado = 'Anulado',
                motivo_anulacion = %s,
                fecha_anulacion = NOW(),
                id_cajero_anula = %s
            WHERE id_pago = %s
            """,
            (motivo, id_cajero, id_pago)
        )

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


def consultar_recibo(id_recibo):

    filas = CrudDAO.ejecutar(
        """
        SELECT r.*, p.id_pedido, p.metodo_pago,
               p.monto, p.estado, p.numero_aprobacion,
               p.referencia_transferencia,
               p.motivo_anulacion,
               c.nombre AS cajero,
               COALESCE(d.costo_envio, 0) AS costo_envio
        FROM recibo r
        JOIN pago p ON r.id_pago = p.id_pago
        JOIN cajero c ON p.id_cajero = c.id_cajero
        LEFT JOIN domicilio d ON p.id_pedido = d.id_pedido
        WHERE r.id_recibo = %s
        """,
        (id_recibo,),
        consulta=True
    )

    if not filas:
        return None, []

    recibo = filas[0]

    detalles = CrudDAO.ejecutar(
        """
        SELECT pr.nombre, dp.cantidad,
               dp.precio_unitario,
               dp.cantidad * dp.precio_unitario AS subtotal
        FROM detalle_pedido dp
        JOIN producto pr ON dp.id_producto = pr.id_producto
        WHERE dp.id_pedido = %s
        ORDER BY dp.id_detalle
        """,
        (recibo["id_pedido"],),
        consulta=True
    )

    return recibo, detalles
