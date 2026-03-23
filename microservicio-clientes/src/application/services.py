from typing import List, Optional
import logging

from src.domain.models.cliente import Cliente
from src.domain.repositories.cliente_repository import ClienteRepository
from src.infrastructure.adapters.messaging.rabbit_publisher import RabbitMQPublisher

logger = logging.getLogger(__name__)


class CrearClienteService:
    """
    Servicio de aplicación para crear clientes.
    Coordina entre el repositorio, la mensajería y las validaciones de negocio.
    """

    def __init__(self, repository: ClienteRepository, publisher: RabbitMQPublisher):
        self.repository = repository
        self.publisher = publisher

    async def ejecutar(self, nombre: str, cel: str, email: str) -> Cliente:
        """
        Crea un nuevo cliente.
        
        Flujo:
        1. Valida los datos
        2. Crea la entidad Cliente
        3. Publica evento a RabbitMQ
        4. El evento es consumido y guardado en la BD
        
        Args:
            nombre: Nombre del cliente
            cel: Celular del cliente
            email: Email del cliente
            
        Returns:
            Cliente creado
        """
        try:
            # Validaciones
            if not nombre or len(nombre) == 0:
                raise ValueError("El nombre no puede estar vacío")
            if not cel or len(cel) == 0:
                raise ValueError("El celular no puede estar vacío")
            if not email or len(email) == 0:
                raise ValueError("El email no puede estar vacío")

            # Crear entidad de dominio
            cliente = Cliente(
                nombre=nombre,
                cel=cel,
                email=email
            )

            # Publicar evento a RabbitMQ
            await self.publisher.publish_cliente_creado(cliente.to_dict())
            
            logger.info(f"Cliente en proceso de creación: {cliente.id}")
            return cliente

        except Exception as e:
            logger.error(f"Error al crear cliente: {str(e)}")
            raise


class ObtenerClientesService:
    """
    Servicio de aplicación para obtener clientes.
    """

    def __init__(self, repository: ClienteRepository):
        self.repository = repository

    async def obtener_todos(self) -> List[Cliente]:
        """Obtiene todos los clientes"""
        try:
            clientes = await self.repository.get_all()
            logger.info(f"Total de clientes obtenidos: {len(clientes)}")
            return clientes
        except Exception as e:
            logger.error(f"Error al obtener clientes: {str(e)}")
            raise

    async def obtener_por_id(self, cliente_id: str) -> Optional[Cliente]:
        """Obtiene un cliente por ID"""
        try:
            cliente = await self.repository.get_by_id(cliente_id)
            if cliente:
                logger.info(f"Cliente obtenido: {cliente_id}")
            else:
                logger.warning(f"Cliente no encontrado: {cliente_id}")
            return cliente
        except Exception as e:
            logger.error(f"Error al obtener cliente: {str(e)}")
            raise


class ActualizarClienteService:
    """
    Servicio de aplicación para actualizar clientes.
    """

    def __init__(self, repository: ClienteRepository):
        self.repository = repository

    async def ejecutar(self, cliente_id: str, nombre: str, cel: str, email: str) -> Cliente:
        """Actualiza un cliente existente"""
        try:
            # Verificar que existe
            existe = await self.repository.exists(cliente_id)
            if not existe:
                raise ValueError(f"Cliente {cliente_id} no existe")

            # Crear entidad actualizada
            cliente = Cliente(
                id=cliente_id,
                nombre=nombre,
                cel=cel,
                email=email
            )

            # Actualizar
            cliente_actualizado = await self.repository.update(cliente)
            logger.info(f"Cliente actualizado: {cliente_id}")
            return cliente_actualizado

        except Exception as e:
            logger.error(f"Error al actualizar cliente: {str(e)}")
            raise


class EliminarClienteService:
    """
    Servicio de aplicación para eliminar clientes.
    """

    def __init__(self, repository: ClienteRepository):
        self.repository = repository

    async def ejecutar(self, cliente_id: str) -> bool:
        """Elimina un cliente"""
        try:
            resultado = await self.repository.delete(cliente_id)
            if resultado:
                logger.info(f"Cliente eliminado: {cliente_id}")
            else:
                logger.warning(f"Cliente no encontrado para eliminar: {cliente_id}")
            return resultado
        except Exception as e:
            logger.error(f"Error al eliminar cliente: {str(e)}")
            raise
