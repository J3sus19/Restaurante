from abc import ABC, abstractmethod
from typing import List, Optional
from ..models.cliente import Cliente


class ClienteRepository(ABC):
    """
    Puerto (interfaz) de repositorio para la entidad Cliente.
    Define el contrato que los adaptadores de infraestructura deben cumplir.
    """

    @abstractmethod
    async def save(self, cliente: Cliente) -> Cliente:
        """Guarda un cliente en la base de datos"""
        pass

    @abstractmethod
    async def get_by_id(self, cliente_id: str) -> Optional[Cliente]:
        """Obtiene un cliente por su ID"""
        pass

    @abstractmethod
    async def get_all(self) -> List[Cliente]:
        """Obtiene todos los clientes"""
        pass

    @abstractmethod
    async def update(self, cliente: Cliente) -> Cliente:
        """Actualiza un cliente existente"""
        pass

    @abstractmethod
    async def delete(self, cliente_id: str) -> bool:
        """Elimina un cliente por su ID"""
        pass

    @abstractmethod
    async def exists(self, cliente_id: str) -> bool:
        """Verifica si un cliente existe"""
        pass
