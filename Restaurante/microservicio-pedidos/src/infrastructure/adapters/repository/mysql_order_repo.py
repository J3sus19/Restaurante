from typing import List, Optional
from sqlalchemy import Column, String, Integer, Numeric, create_engine, select, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import async_sessionmaker
from decimal import Decimal
import logging

from src.domain.models.pedido import Pedido
from src.domain.repositories.pedido_repository import PedidoRepository

logger = logging.getLogger(__name__)

Base = declarative_base()


class PedidoORM(Base):
    """Modelo ORM para la tabla de pedidos en MySQL"""
    __tablename__ = "pedidos"

    id = Column(String(36), primary_key=True)
    descripcion = Column(String(500), nullable=False)
    nombre_pedido = Column(String(10), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio = Column(Numeric(10, 2), nullable=False)
    cliente_id = Column(String(36), nullable=False)

    def to_domain(self) -> Pedido:
        """Convierte ORM a modelo de dominio"""
        return Pedido(
            id=self.id,
            descripcion=self.descripcion,
            nombre_pedido=self.nombre_pedido,
            cantidad=self.cantidad,
            precio=Decimal(str(self.precio)),
            cliente_id=self.cliente_id,
        )

    @staticmethod
    def from_domain(pedido: Pedido) -> "PedidoORM":
        """Crea ORM desde modelo de dominio"""
        return PedidoORM(
            id=pedido.id,
            descripcion=pedido.descripcion,
            nombre_pedido=pedido.nombre_pedido,
            cantidad=pedido.cantidad,
            precio=pedido.precio,
            cliente_id=pedido.cliente_id,
        )


class MySQLPedidoRepository(PedidoRepository):
    """
    Adaptador de repositorio para MySQL.
    Implementa la interfaz PedidoRepository para MySQL.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, pedido: Pedido) -> Pedido:
        """Guarda un pedido en MySQL"""
        try:
            pedido_orm = PedidoORM.from_domain(pedido)
            self.session.add(pedido_orm)
            await self.session.commit()
            await self.session.refresh(pedido_orm)
            logger.info(f"Pedido guardado: {pedido.id}")
            return pedido_orm.to_domain()
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al guardar pedido: {str(e)}")
            raise

    async def get_by_id(self, pedido_id: str) -> Optional[Pedido]:
        """Obtiene un pedido por ID"""
        try:
            query = select(PedidoORM).where(PedidoORM.id == pedido_id)
            result = await self.session.execute(query)
            pedido_orm = result.scalars().first()
            return pedido_orm.to_domain() if pedido_orm else None
        except Exception as e:
            logger.error(f"Error al obtener pedido: {str(e)}")
            raise

    async def get_all(self) -> List[Pedido]:
        """Obtiene todos los pedidos"""
        try:
            query = select(PedidoORM)
            result = await self.session.execute(query)
            pedidos_orm = result.scalars().all()
            return [p.to_domain() for p in pedidos_orm]
        except Exception as e:
            logger.error(f"Error al obtener pedidos: {str(e)}")
            raise

    async def get_by_cliente_id(self, cliente_id: str) -> List[Pedido]:
        """Obtiene todos los pedidos de un cliente"""
        try:
            query = select(PedidoORM).where(PedidoORM.cliente_id == cliente_id)
            result = await self.session.execute(query)
            pedidos_orm = result.scalars().all()
            return [p.to_domain() for p in pedidos_orm]
        except Exception as e:
            logger.error(f"Error al obtener pedidos del cliente: {str(e)}")
            raise

    async def update(self, pedido: Pedido) -> Pedido:
        """Actualiza un pedido existente"""
        try:
            existing = await self.get_by_id(pedido.id)
            if not existing:
                raise ValueError(f"Pedido {pedido.id} no existe")
            
            pedido_orm = PedidoORM.from_domain(pedido)
            await self.session.merge(pedido_orm)
            await self.session.commit()
            logger.info(f"Pedido actualizado: {pedido.id}")
            return pedido
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al actualizar pedido: {str(e)}")
            raise

    async def delete(self, pedido_id: str) -> bool:
        """Elimina un pedido"""
        try:
            query = delete(PedidoORM).where(PedidoORM.id == pedido_id)
            result = await self.session.execute(query)
            await self.session.commit()
            logger.info(f"Pedido eliminado: {pedido_id}")
            return result.rowcount > 0
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al eliminar pedido: {str(e)}")
            raise

    async def exists(self, pedido_id: str) -> bool:
        """Verifica si existe un pedido"""
        try:
            pedido = await self.get_by_id(pedido_id)
            return pedido is not None
        except Exception as e:
            logger.error(f"Error al verificar existencia: {str(e)}")
            raise
