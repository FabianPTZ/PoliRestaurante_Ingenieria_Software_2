from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Producto:
    id_producto: int | None
    nombre: str
    descripcion: str
    precio: Decimal
    disponibilidad: int
    id_categoria: int
    categoria: str = ""