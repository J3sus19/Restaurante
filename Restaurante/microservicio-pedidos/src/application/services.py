from typing import List, Optional
import logging

from src.domain.models.pedido import Pedido
from src.domain.repositories.pedido_repository import PedidoRepository
from src.infrastructure.adapters.messaging.rabbit_publisher import RabbitMQPublisher
from src.infrastructure.cache.clientes_cache import clientes_cache

logger = logging.getLogger(__name__)


class CrearPedidoService:
    """
    Servicio de aplicación para crear pedidos.
    Coordina entre el repositorio, la mensajería y las validaciones de negocio.
    """

    def __init__(self, repository: PedidoRepository, publisher: RabbitMQPublisher):
        self.repository = repository
        self.publisher = publisher

    async def ejecutar(self, descripcion: str, nombre_pedido: str, cantidad: int, precio: float, cliente_id: str) -> Pedido:
        """
        Crea un nuevo pedido.
        
        Flujo:
        1. Valida los datos
        2. Crea la entidad Pedido
        3. Publica evento a RabbitMQ
        4. El evento es consumido y guardado en la BD
        
        Args:
            descripcion: Descripción del pedido
            nombre_pedido: Nombre del pedido (máx 10 caracteres)
            cantidad: Cantidad
            precio: Precio unitario
            cliente_id: ID del cliente
            
        Returns:
            Pedido creado
        """
        try:
            from decimal import Decimal

            # Validaciones
            if not descripcion or len(descripcion) == 0:
                raise ValueError("La descripción no puede estar vacía")
            if not nombre_pedido or len(nombre_pedido) == 0:
                raise ValueError("El nombre del pedido no puede estar vacío")
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor a 0")
            if precio < 0:
                raise ValueError("El precio no puede ser negativo")
            if not cliente_id:
                raise ValueError("El cliente_id es requerido")
            if not clientes_cache.exists(cliente_id):
                raise ValueError("El cliente_id no existe en cache local")

            # Crear entidad de dominio
            pedido = Pedido(
                descripcion=descripcion,
                nombre_pedido=nombre_pedido,
                cantidad=cantidad,
                precio=Decimal(str(precio)),
                cliente_id=cliente_id
            )

            # Publicar evento a RabbitMQ
            await self.publisher.publish_pedido_creado(pedido.to_dict())
            
            logger.info(f"Pedido en proceso de creación: {pedido.id}")
            return pedido

        except Exception as e:
            logger.error(f"Error al crear pedido: {str(e)}")
            raise


class ObtenerPedidosService:
    """
    Servicio de aplicación para obtener pedidos.
    """

    def __init__(self, repository: PedidoRepository):
        self.repository = repository

    async def obtener_todos(self) -> List[Pedido]:
        """Obtiene todos los pedidos"""
        try:
            pedidos = await self.repository.get_all()
            logger.info(f"Total de pedidos obtenidos: {len(pedidos)}")
            return pedidos
        except Exception as e:
            logger.error(f"Error al obtener pedidos: {str(e)}")
            raise

    async def obtener_por_id(self, pedido_id: str) -> Optional[Pedido]:
        """Obtiene un pedido por ID"""
        try:
            pedido = await self.repository.get_by_id(pedido_id)
            if pedido:
                logger.info(f"Pedido obtenido: {pedido_id}")
            else:
                logger.warning(f"Pedido no encontrado: {pedido_id}")
            return pedido
        except Exception as e:
            logger.error(f"Error al obtener pedido: {str(e)}")
            raise

    async def obtener_por_cliente(self, cliente_id: str) -> List[Pedido]:
        """Obtiene todos los pedidos de un cliente"""
        try:
            pedidos = await self.repository.get_by_cliente_id(cliente_id)
            logger.info(f"Pedidos del cliente {cliente_id}: {len(pedidos)}")
            return pedidos
        except Exception as e:
            logger.error(f"Error al obtener pedidos del cliente: {str(e)}")
            raise


class ActualizarPedidoService:
    """
    Servicio de aplicación para actualizar pedidos.
    """

    def __init__(self, repository: PedidoRepository):
        self.repository = repository

    async def ejecutar(self, pedido_id: str, descripcion: str, nombre_pedido: str, 
                      cantidad: int, precio: float, cliente_id: str) -> Pedido:
        """Actualiza un pedido existente"""
        try:
            from decimal import Decimal
            
            # Verificar que existe
            existe = await self.repository.exists(pedido_id)
            if not existe:
                raise ValueError(f"Pedido {pedido_id} no existe")

            # Crear entidad actualizada
            pedido = Pedido(
                id=pedido_id,
                descripcion=descripcion,
                nombre_pedido=nombre_pedido,
                cantidad=cantidad,
                precio=Decimal(str(precio)),
                cliente_id=cliente_id
            )

            # Actualizar
            pedido_actualizado = await self.repository.update(pedido)
            logger.info(f"Pedido actualizado: {pedido_id}")
            return pedido_actualizado

        except Exception as e:
            logger.error(f"Error al actualizar pedido: {str(e)}")
            raise


class EliminarPedidoService:
    """
    Servicio de aplicación para eliminar pedidos.
    """

    def __init__(self, repository: PedidoRepository):
        self.repository = repository

    async def ejecutar(self, pedido_id: str) -> bool:
        """Elimina un pedido"""
        try:
            resultado = await self.repository.delete(pedido_id)
            if resultado:
                logger.info(f"Pedido eliminado: {pedido_id}")
            else:
                logger.warning(f"Pedido no encontrado para eliminar: {pedido_id}")
            return resultado
        except Exception as e:
            logger.error(f"Error al eliminar pedido: {str(e)}")
            raise
