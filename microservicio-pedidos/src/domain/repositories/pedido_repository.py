from abc import ABC, abstractmethod
from typing import List, Optional
from ..models.pedido import Pedido


class PedidoRepository(ABC):
    """
    Puerto (interfaz) de repositorio para la entidad Pedido.
    Define el contrato que los adaptadores de infraestructura deben cumplir.
    """

    @abstractmethod
    async def save(self, pedido: Pedido) -> Pedido:
        """Guarda un pedido en la base de datos"""
        pass

    @abstractmethod
    async def get_by_id(self, pedido_id: str) -> Optional[Pedido]:
        """Obtiene un pedido por su ID"""
        pass

    @abstractmethod
    async def get_all(self) -> List[Pedido]:
        """Obtiene todos los pedidos"""
        pass

    @abstractmethod
    async def get_by_cliente_id(self, cliente_id: str) -> List[Pedido]:
        """Obtiene todos los pedidos de un cliente"""
        pass

    @abstractmethod
    async def update(self, pedido: Pedido) -> Pedido:
        """Actualiza un pedido existente"""
        pass

    @abstractmethod
    async def delete(self, pedido_id: str) -> bool:
        """Elimina un pedido por su ID"""
        pass

    @abstractmethod
    async def exists(self, pedido_id: str) -> bool:
        """Verifica si un pedido existe"""
        pass
