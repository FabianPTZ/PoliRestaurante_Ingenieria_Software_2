MODULOS = {
    "categoria": {
        "titulo": "Categorías",
        "pk": "id_categoria",
        "campos": {
            "nombre": {
                "label": "Nombre",
                "tipo": "text",
                "max": 255,
                "required": True
            }
        }
    },

    "producto": {
        "titulo": "Productos",
        "pk": "id_producto",
        "campos": {
            "nombre": {
                "label": "Nombre",
                "tipo": "text",
                "max": 100,
                "required": True
            },
            "descripcion": {
                "label": "Descripción",
                "tipo": "textarea",
                "max": 255,
                "required": False
            },
            "precio": {
                "label": "Precio (COP)",
                "tipo": "number",
                "required": True
            },
            "id_categoria": {
                "label": "Categoría",
                "tipo": "select",
                "relacion": "categoria",
                "required": True
            },
            "disponibilidad": {
                "label": "Disponibilidad",
                "tipo": "select",
                "opciones": [
                    (1, "Disponible"),
                    (0, "No disponible")
                ],
                "required": True
            }
        }
    }
}

# ==========================================
# MODULOS DE EMPLEADOS
# ==========================================

def campos_empleado():
    return {
        "nombre": {
            "label": "Nombre completo",
            "tipo": "text",
            "max": 100,
            "required": True
        },
        "usuario_login": {
            "label": "Usuario",
            "tipo": "text",
            "max": 50,
            "required": True
        },
        "contrasena_hash": {
            "label": "Contraseña",
            "tipo": "password",
            "required": True,
            "privado": True
        },
        "estado": {
            "label": "Estado",
            "tipo": "select",
            "opciones": [
                (1, "Activo"),
                (0, "Inactivo")
            ],
            "required": True
        }
    }


for tabla, titulo in [
    ("administrador", "Administradores"),
    ("cajero", "Cajeros"),
    ("mesero", "Meseros"),
    ("cocina", "Cocina"),
    ("domiciliario", "Domiciliarios")
]:
    MODULOS[tabla] = {
        "titulo": titulo,
        "pk": f"id_{tabla}",
        "campos": campos_empleado()
    }


MODULOS["domiciliario"]["campos"].update({
    "documento": {
        "label": "Documento",
        "tipo": "text",
        "max": 20,
        "required": True
    },
    "telefono": {
        "label": "Teléfono",
        "tipo": "text",
        "max": 20,
        "required": True
    },
    "tipo_vehiculo": {
        "label": "Tipo de vehículo",
        "tipo": "text",
        "max": 30,
        "required": False
    },
    "placa": {
        "label": "Placa",
        "tipo": "text",
        "max": 10,
        "required": False
    },
    "disponibilidad": {
        "label": "Disponibilidad",
        "tipo": "select",
        "opciones": [
            ("Disponible", "Disponible"),
            ("Ocupado", "Ocupado"),
            ("No disponible", "No disponible")
        ],
        "required": True
    }
})


# ==========================================
# VEHICULOS DEFINITIVOS
# ==========================================

MODULOS["domiciliario"]["campos"]["tipo_vehiculo"] = {
    "label": "Tipo de vehículo",
    "tipo": "select",
    "opciones": [
        ("Bicicleta", "Bicicleta"),
        ("Moto", "Moto")
    ],
    "required": True
}

MODULOS["domiciliario"]["campos"]["placa"].update({
    "label": "Placa",
    "required": False,
    "mayusculas": True
})


# ELIMINAR DOCUMENTO DEL FORMULARIO
MODULOS["domiciliario"]["campos"].pop("documento", None)


# ==========================================
# CLIENTES, MESAS Y RESERVAS
# ==========================================

MODULOS["cliente"] = {
    "titulo": "Clientes",
    "pk": "id_cliente",
    "campos": {
        "nombre": {
            "label": "Nombre completo",
            "tipo": "text",
            "max": 100,
            "required": True
        },
        "telefono": {
            "label": "Teléfono",
            "tipo": "text",
            "max": 20,
            "required": False
        },
        "correo": {
            "label": "Correo electrónico",
            "tipo": "email",
            "max": 100,
            "required": False
        }
    }
}

MODULOS["mesa"] = {
    "titulo": "Mesas",
    "pk": "id_mesa",
    "campos": {
        "numero": {
            "label": "Número de mesa",
            "tipo": "integer",
            "required": True
        },
        "estado": {
            "label": "Estado",
            "tipo": "select",
            "opciones": [
                ("Libre", "Libre"),
                ("Ocupada", "Ocupada"),
                ("Reservada", "Reservada"),
                ("Fuera de servicio", "Fuera de servicio")
            ],
            "required": True
        }
    }
}

MODULOS["reserva"] = {
    "titulo": "Reservas",
    "pk": "id_reserva",
    "campos": {
        "id_cliente": {
            "label": "Cliente",
            "tipo": "select",
            "relacion": "cliente",
            "required": True
        },
        "id_mesa": {
            "label": "Mesa",
            "tipo": "select",
            "relacion": "mesa",
            "required": True
        },
        "fecha_reserva": {
            "label": "Fecha y hora",
            "tipo": "datetime-local",
            "required": True
        },
        "cantidad_personas": {
            "label": "Cantidad de personas",
            "tipo": "integer",
            "required": True
        },
        "estado": {
            "label": "Estado",
            "tipo": "select",
            "opciones": [
                ("Pendiente", "Pendiente"),
                ("Confirmada", "Confirmada"),
                ("Completada", "Completada"),
                ("Cancelada", "Cancelada")
            ],
            "required": True
        }
    }
}


# ==========================================
# INVENTARIO Y COMPRAS
# ==========================================

MODULOS["inventario"] = {
    "titulo": "Inventario",
    "pk": "id_inventario",
    "campos": {
        "nombre_insumo": {
            "label": "Nombre del insumo",
            "tipo": "text",
            "max": 100,
            "required": True
        },
        "cantidad": {
            "label": "Existencias actuales",
            "tipo": "number",
            "required": False,
            "calculado": True
        },
        "unidad_medida": {
            "label": "Unidad de medida",
            "tipo": "select",
            "opciones": [
                ("Kilogramo", "Kilogramo"),
                ("Gramo", "Gramo"),
                ("Litro", "Litro"),
                ("Mililitro", "Mililitro"),
                ("Unidad", "Unidad"),
                ("Paquete", "Paquete"),
                ("Caja", "Caja")
            ],
            "required": True
        },
        "stock_minimo": {
            "label": "Stock mínimo",
            "tipo": "number",
            "required": True
        }
    }
}

MODULOS["movimiento_inventario"] = {
    "titulo": "Movimientos",
    "pk": "id_movimiento",
    "solo_crear": True,
    "campos": {
        "id_inventario": {
            "label": "Insumo",
            "tipo": "select",
            "relacion": "inventario",
            "required": True
        },
        "tipo_movimiento": {
            "label": "Tipo de movimiento",
            "tipo": "select",
            "opciones": [
                ("Entrada", "Entrada"),
                ("Salida", "Salida")
            ],
            "required": True
        },
        "cantidad": {
            "label": "Cantidad",
            "tipo": "number",
            "required": True
        },
        "motivo": {
            "label": "Motivo",
            "tipo": "textarea",
            "max": 255,
            "required": True
        },
        "id_administrador": {
            "label": "Administrador",
            "tipo": "select",
            "relacion": "administrador",
            "required": True
        },
        "fecha_movimiento": {
            "label": "Fecha del movimiento",
            "tipo": "datetime-local",
            "calculado": True,
            "required": False
        }
    }
}

MODULOS["compra"] = {
    "titulo": "Compras",
    "pk": "id_compra",
    "campos": {
        "id_administrador": {
            "label": "Administrador",
            "tipo": "select",
            "relacion": "administrador",
            "required": True
        },
        "nombre_proveedor": {
            "label": "Proveedor",
            "tipo": "text",
            "max": 100,
            "required": True
        },
        "numero_factura": {
            "label": "Número de factura",
            "tipo": "text",
            "max": 50,
            "required": False
        },
        "fecha_compra": {
            "label": "Fecha de compra",
            "tipo": "datetime-local",
            "required": True
        },
        "total": {
            "label": "Total (COP)",
            "tipo": "number",
            "calculado": True,
            "required": False
        },
        "estado": {
            "label": "Estado",
            "tipo": "select",
            "opciones": [
                ("Pendiente", "Pendiente"),
                ("Confirmada", "Confirmada"),
                ("Cancelada", "Cancelada")
            ],
            "required": True
        },
        "observaciones": {
            "label": "Observaciones",
            "tipo": "textarea",
            "max": 1000,
            "required": False
        }
    }
}

MODULOS["detalle_compra"] = {
    "titulo": "Detalles de compra",
    "pk": "id_detalle_compra",
    "campos": {
        "id_compra": {
            "label": "Compra",
            "tipo": "select",
            "relacion": "compra",
            "required": True
        },
        "id_inventario": {
            "label": "Insumo",
            "tipo": "select",
            "relacion": "inventario",
            "required": True
        },
        "cantidad": {
            "label": "Cantidad",
            "tipo": "number",
            "required": True
        },
        "precio_unitario": {
            "label": "Precio unitario (COP)",
            "tipo": "number",
            "required": True
        },
        "subtotal": {
            "label": "Subtotal (COP)",
            "tipo": "number",
            "calculado": True,
            "required": False
        }
    }
}


# ==========================================
# PEDIDOS Y DOMICILIOS
# ==========================================

def campo_pedido(label, tipo="text", required=True, **extras):
    return {
        "label": label,
        "tipo": tipo,
        "required": required,
        **extras
    }


def opciones_pedido(*valores):
    return [(valor, valor) for valor in valores]


MODULOS["pedido"] = {
    "titulo": "Pedidos",
    "pk": "id_pedido",
    "campos": {
        "tipo_pedido": campo_pedido(
            "Tipo de pedido", "select",
            opciones=[
                ("MESA", "Mesa"),
                ("PARA_LLEVAR", "Para llevar"),
                ("DOMICILIO", "Domicilio")
            ]
        ),
        "id_mesa": campo_pedido(
            "Mesa", "select", False,
            relacion="mesa"
        ),
        "id_mesero": campo_pedido(
            "Mesero", "select",
            relacion="mesero"
        ),
        "direccion_entrega": campo_pedido(
            "Dirección de entrega", "text", False,
            max=255
        ),
        "observaciones": campo_pedido(
            "Observaciones", "textarea", False,
            max=200
        ),
        "estado": campo_pedido(
            "Estado", "select",
            opciones=opciones_pedido(
                "Pendiente",
                "En preparación",
                "Listo",
                "Entregado"
            )
        ),
        "total": campo_pedido(
            "Total (COP)", "number", False,
            calculado=True
        ),
        "fecha_creacion": campo_pedido(
            "Fecha de creación", "datetime-local", False,
            calculado=True
        )
    }
}

MODULOS["detalle_pedido"] = {
    "titulo": "Detalles de pedido",
    "pk": "id_detalle",
    "campos": {
        "id_pedido": campo_pedido(
            "Pedido", "select",
            relacion="pedido"
        ),
        "id_producto": campo_pedido(
            "Producto", "select",
            relacion="producto"
        ),
        "cantidad": campo_pedido(
            "Cantidad", "integer"
        ),
        "precio_unitario": campo_pedido(
            "Precio unitario (COP)", "number", False,
            calculado=True
        ),
        "notas": campo_pedido(
            "Notas", "textarea", False,
            max=255
        )
    }
}

MODULOS["historial_estado"] = {
    "titulo": "Historial de estados",
    "pk": "id_historial",
    "solo_lectura": True,
    "solo_crear": True,
    "campos": {
        "id_pedido": campo_pedido(
            "Pedido", "select",
            relacion="pedido"
        ),
        "estado_anterior": campo_pedido(
            "Estado anterior", required=False
        ),
        "estado": campo_pedido("Nuevo estado"),
        "fecha": campo_pedido(
            "Fecha", "datetime-local"
        ),
        "rol_usuario_cambio": campo_pedido("Rol responsable"),
        "id_usuario_cambio": campo_pedido(
            "ID responsable", "integer"
        )
    }
}

MODULOS["domicilio"] = {
    "titulo": "Domicilios",
    "pk": "id_domicilio",
    "campos": {
        "id_pedido": campo_pedido(
            "Pedido", "select",
            relacion="pedido"
        ),
        "id_cliente": campo_pedido(
            "Cliente", "select",
            relacion="cliente"
        ),
        "id_domiciliario": campo_pedido(
            "Domiciliario", "select", False,
            relacion="domiciliario"
        ),
        "costo_envio": campo_pedido(
            "Costo de envío (COP)", "number"
        ),
        "estado": campo_pedido(
            "Estado", "select",
            opciones=opciones_pedido(
                "Pendiente",
                "Asignado",
                "En camino",
                "Entregado"
            )
        ),
        "fecha_asignacion": campo_pedido(
            "Fecha de asignación", "datetime-local", False,
            calculado=True
        ),
        "fecha_salida": campo_pedido(
            "Fecha de salida", "datetime-local", False,
            calculado=True
        ),
        "fecha_entrega": campo_pedido(
            "Fecha de entrega", "datetime-local", False,
            calculado=True
        ),
        "observaciones": campo_pedido(
            "Observaciones", "textarea", False,
            max=1000
        )
    }
}


# ==========================================
# PAGOS Y RECIBOS
# ==========================================

MODULOS["pago"] = {
    "titulo": "Pagos",
    "pk": "id_pago",
    "solo_crear": True,
    "campos": {
        "id_pedido": campo_pedido(
            "Pedido", "select", relacion="pedido"
        ),
        "id_cajero": campo_pedido(
            "Cajero", "select", relacion="cajero"
        ),
        "metodo_pago": campo_pedido(
            "Método de pago", "select",
            opciones=opciones_pedido(
                "Efectivo", "Tarjeta", "Transferencia"
            )
        ),
        "monto": campo_pedido(
            "Total pagado (COP)", "number", False,
            calculado=True
        ),
        "numero_aprobacion": campo_pedido(
            "Número de aprobación", "text", False,
            max=20
        ),
        "referencia_transferencia": campo_pedido(
            "Referencia de transferencia", "text", False,
            max=30
        ),
        "fecha_pago": campo_pedido(
            "Fecha de pago", "datetime-local", False,
            calculado=True
        ),
        "estado": campo_pedido(
            "Estado", calculado=True
        ),
        "motivo_anulacion": campo_pedido(
            "Motivo de anulación", "text", False,
            calculado=True
        ),
        "fecha_anulacion": campo_pedido(
            "Fecha de anulación", "datetime-local", False,
            calculado=True
        ),
        "id_cajero_anula": campo_pedido(
            "Cajero que anula", "select", False,
            relacion="cajero", calculado=True
        )
    }
}

MODULOS["recibo"] = {
    "titulo": "Recibos",
    "pk": "id_recibo",
    "solo_lectura": True,
    "solo_crear": True,
    "campos": {
        "id_pago": campo_pedido(
            "Pago", "select", relacion="pago"
        ),
        "numero_recibo": campo_pedido(
            "Número de recibo"
        ),
        "monto_recibido": campo_pedido(
            "Monto recibido (COP)", "number", False
        ),
        "cambio": campo_pedido(
            "Cambio (COP)", "number"
        ),
        "fecha_emision": campo_pedido(
            "Fecha de emisión", "datetime-local"
        )
    }
}
