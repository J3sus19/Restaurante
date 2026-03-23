from typing import List, Optional
from sqlalchemy import Column, String, create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.ext.asyncio import async_sessionmaker
import logging

from src.domain.models.cliente import Cliente
from src.domain.repositories.cliente_repository import ClienteRepository

logger = logging.getLogger(__name__)

Base = declarative_base()


class ClienteORM(Base):
    """Modelo ORM para la tabla de clientes en PostgreSQL"""
    __tablename__ = "clientes"

    id = Column(String(36), primary_key=True)
    nombre = Column(String(255), nullable=False)
    cel = Column(String(20), nullable=False)
    email = Column(String(255), nullable=False, unique=True)

    def to_domain(self) -> Cliente:
        """Convierte ORM a modelo de dominio"""
        return Cliente(
            id=self.id,
            nombre=self.nombre,
            cel=self.cel,
            email=self.email,
        )

    @staticmethod
    def from_domain(cliente: Cliente) -> "ClienteORM":
        """Crea ORM desde modelo de dominio"""
        return ClienteORM(
            id=cliente.id,
            nombre=cliente.nombre,
            cel=cliente.cel,
            email=cliente.email,
        )


class PostgresClientRepository(ClienteRepository):
    """
    Adaptador de repositorio para PostgreSQL.
    Implementa la interfaz ClienteRepository para PostgreSQL.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, cliente: Cliente) -> Cliente:
        """Guarda un cliente en PostgreSQL"""
        try:
            cliente_orm = ClienteORM.from_domain(cliente)
            self.session.add(cliente_orm)
            await self.session.commit()
            await self.session.refresh(cliente_orm)
            logger.info(f"Cliente guardado: {cliente.id}")
            return cliente_orm.to_domain()
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al guardar cliente: {str(e)}")
            raise

    async def get_by_id(self, cliente_id: str) -> Optional[Cliente]:
        """Obtiene un cliente por ID"""
        try:
            from sqlalchemy import select
            query = select(ClienteORM).where(ClienteORM.id == cliente_id)
            result = await self.session.execute(query)
            cliente_orm = result.scalars().first()
            return cliente_orm.to_domain() if cliente_orm else None
        except Exception as e:
            logger.error(f"Error al obtener cliente: {str(e)}")
            raise

    async def get_all(self) -> List[Cliente]:
        """Obtiene todos los clientes"""
        try:
            from sqlalchemy import select
            query = select(ClienteORM)
            result = await self.session.execute(query)
            clientes_orm = result.scalars().all()
            return [c.to_domain() for c in clientes_orm]
        except Exception as e:
            logger.error(f"Error al obtener clientes: {str(e)}")
            raise

    async def update(self, cliente: Cliente) -> Cliente:
        """Actualiza un cliente existente"""
        try:
            existing = await self.get_by_id(cliente.id)
            if not existing:
                raise ValueError(f"Cliente {cliente.id} no existe")
            
            cliente_orm = ClienteORM.from_domain(cliente)
            await self.session.merge(cliente_orm)
            await self.session.commit()
            logger.info(f"Cliente actualizado: {cliente.id}")
            return cliente
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al actualizar cliente: {str(e)}")
            raise

    async def delete(self, cliente_id: str) -> bool:
        """Elimina un cliente"""
        try:
            from sqlalchemy import select, delete
            query = delete(ClienteORM).where(ClienteORM.id == cliente_id)
            result = await self.session.execute(query)
            await self.session.commit()
            logger.info(f"Cliente eliminado: {cliente_id}")
            return result.rowcount > 0
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error al eliminar cliente: {str(e)}")
            raise

    async def exists(self, cliente_id: str) -> bool:
        """Verifica si existe un cliente"""
        try:
            cliente = await self.get_by_id(cliente_id)
            return cliente is not None
        except Exception as e:
            logger.error(f"Error al verificar existencia: {str(e)}")
            raise
