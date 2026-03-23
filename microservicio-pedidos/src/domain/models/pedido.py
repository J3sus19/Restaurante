from dataclasses import dataclass, field
from typing import Optional
from decimal import Decimal
import uuid


@dataclass
class Pedido:
    """
    Entidad de dominio: Pedido
    
    Atributos:
    - id: UUID único para el pedido
    - descripcion: Descripción del pedido
    - nombre_pedido: Nombre del pedido (máximo 10 caracteres)
    - cantidad: Cantidad del producto
    - precio: Precio unitario (2 decimales)
    - cliente_id: ID del cliente que realiza el pedido
    """
    descripcion: str
    nombre_pedido: str
    cantidad: int
    precio: Decimal
    cliente_id: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        """Validaciones post inicialización"""
        if len(self.nombre_pedido) > 10:
            raise ValueError("El nombre del pedido no puede exceder 10 caracteres")
        if self.cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a 0")
        if self.precio < 0:
            raise ValueError("El precio no puede ser negativo")

    def to_dict(self) -> dict:
        """Convierte el pedido a diccionario"""
        return {
            "id": self.id,
            "descripcion": self.descripcion,
            "nombre_pedido": self.nombre_pedido,
            "cantidad": self.cantidad,
            "precio": str(self.precio),
            "cliente_id": self.cliente_id,
        }

    @staticmethod
    def from_dict(data: dict) -> "Pedido":
        """Crea una instancia de Pedido desde un diccionario"""
        return Pedido(
            id=data.get("id", str(uuid.uuid4())),
            descripcion=data.get("descripcion"),
            nombre_pedido=data.get("nombre_pedido"),
            cantidad=data.get("cantidad"),
            precio=Decimal(str(data.get("precio"))),
            cliente_id=data.get("cliente_id"),
        )

    def calcular_total(self) -> Decimal:
        """Calcula el total del pedido (cantidad * precio)"""
        return Decimal(self.cantidad) * self.precio
