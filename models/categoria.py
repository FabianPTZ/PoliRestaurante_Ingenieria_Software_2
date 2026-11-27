from dataclasses import dataclass


@dataclass
class Categoria:
    id_categoria: int | None
    nombre: str