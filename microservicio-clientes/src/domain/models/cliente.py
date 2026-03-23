from dataclasses import dataclass, field
from typing import Optional
import uuid


@dataclass
class Cliente:
    """
    Entidad de dominio: Cliente
    
    Atributos:
    - id: UUID único para el cliente
    - nombre: Nombre del cliente
    - cel: Número de celular
    - email: Correo electrónico del cliente
    """
    nombre: str
    cel: str
    email: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        """Convierte el cliente a diccionario"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "cel": self.cel,
            "email": self.email,
        }

    @staticmethod
    def from_dict(data: dict) -> "Cliente":
        """Crea una instancia de Cliente desde un diccionario"""
        return Cliente(
            id=data.get("id", str(uuid.uuid4())),
            nombre=data.get("nombre"),
            cel=data.get("cel"),
            email=data.get("email"),
        )
