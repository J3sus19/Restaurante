from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
import logging

from src.domain.models.pedido import Pedido
from src.application.services import (
    CrearPedidoService,
    ObtenerPedidosService,
    ActualizarPedidoService,
    EliminarPedidoService
)
from src.infrastructure.cache.clientes_cache import clientes_cache
from src.infrastructure.adapters.repository.mysql_order_repo import MySQLPedidoRepository

logger = logging.getLogger(__name__)


# Schemas Pydantic
class PedidoRequest(BaseModel):
    """Schema para crear/actualizar pedido"""
    descripcion: str
    nombre_pedido: str
    cantidad: int
    precio: float
    cliente_id: str


class PedidoResponse(BaseModel):
    """Schema para respuesta de pedido"""
    id: str
    descripcion: str
    nombre_pedido: str
    cantidad: int
    precio: str
    cliente_id: str

    class Config:
        from_attributes = True


# Router
router = APIRouter(prefix="/pedidos", tags=["pedidos"])


# Inyecciones de dependencia
async def get_repository(request: Request):
    """Entrega repositorio con sesion async por request."""
    session_factory = request.app.state.async_session_factory
    async with session_factory() as session:
        yield MySQLPedidoRepository(session)


def get_publisher(request: Request):
    """Entrega publisher inicializado en startup."""
    return request.app.state.publisher


def get_crear_pedido_service(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
) -> CrearPedidoService:
    """Obtiene el servicio para crear pedidos"""
    return CrearPedidoService(repository, publisher)


def get_obtener_pedidos_service(repository=Depends(get_repository)) -> ObtenerPedidosService:
    """Obtiene el servicio para obtener pedidos"""
    return ObtenerPedidosService(repository)


def get_actualizar_pedido_service(repository=Depends(get_repository)) -> ActualizarPedidoService:
    """Obtiene el servicio para actualizar pedidos"""
    return ActualizarPedidoService(repository)


def get_eliminar_pedido_service(repository=Depends(get_repository)) -> EliminarPedidoService:
    """Obtiene el servicio para eliminar pedidos"""
    return EliminarPedidoService(repository)


# Endpoints
@router.post("", response_model=PedidoResponse, status_code=201)
async def crear_pedido(
    pedido_data: PedidoRequest,
    service: CrearPedidoService = Depends(get_crear_pedido_service)
) -> PedidoResponse:
    """
    Crea un nuevo pedido.
    
    El pedido se publica a la cola de RabbitMQ y es procesado de forma asíncrona.
    """
    try:
        pedido = await service.ejecutar(
            descripcion=pedido_data.descripcion,
            nombre_pedido=pedido_data.nombre_pedido,
            cantidad=pedido_data.cantidad,
            precio=pedido_data.precio,
            cliente_id=pedido_data.cliente_id
        )
        return PedidoResponse(**pedido.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creando pedido: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("", response_model=List[PedidoResponse])
async def obtener_pedidos(
    service: ObtenerPedidosService = Depends(get_obtener_pedidos_service)
) -> List[PedidoResponse]:
    """Obtiene todos los pedidos"""
    try:
        pedidos = await service.obtener_todos()
        return [PedidoResponse(**pedido.to_dict()) for pedido in pedidos]
    except Exception as e:
        logger.error(f"Error obteniendo pedidos: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/{pedido_id}", response_model=PedidoResponse)
async def obtener_pedido(
    pedido_id: str,
    service: ObtenerPedidosService = Depends(get_obtener_pedidos_service)
) -> PedidoResponse:
    """Obtiene un pedido por ID"""
    try:
        pedido = await service.obtener_por_id(pedido_id)
        if not pedido:
            raise HTTPException(status_code=404, detail=f"Pedido {pedido_id} no encontrado")
        return PedidoResponse(**pedido.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo pedido: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/cliente/{cliente_id}", response_model=List[PedidoResponse])
async def obtener_pedidos_cliente(
    cliente_id: str,
    service: ObtenerPedidosService = Depends(get_obtener_pedidos_service)
) -> List[PedidoResponse]:
    """Obtiene todos los pedidos de un cliente"""
    try:
        pedidos = await service.obtener_por_cliente(cliente_id)
        return [PedidoResponse(**pedido.to_dict()) for pedido in pedidos]
    except Exception as e:
        logger.error(f"Error obteniendo pedidos del cliente: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.put("/{pedido_id}", response_model=PedidoResponse)
async def actualizar_pedido(
    pedido_id: str,
    pedido_data: PedidoRequest,
    service: ActualizarPedidoService = Depends(get_actualizar_pedido_service)
) -> PedidoResponse:
    """Actualiza un pedido"""
    try:
        pedido = await service.ejecutar(
            pedido_id=pedido_id,
            descripcion=pedido_data.descripcion,
            nombre_pedido=pedido_data.nombre_pedido,
            cantidad=pedido_data.cantidad,
            precio=pedido_data.precio,
            cliente_id=pedido_data.cliente_id
        )
        return PedidoResponse(**pedido.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error actualizando pedido: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.delete("/{pedido_id}", status_code=204)
async def eliminar_pedido(
    pedido_id: str,
    service: EliminarPedidoService = Depends(get_eliminar_pedido_service)
):
    """Elimina un pedido"""
    try:
        resultado = await service.ejecutar(pedido_id)
        if not resultado:
            raise HTTPException(status_code=404, detail=f"Pedido {pedido_id} no encontrado")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error eliminando pedido: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "pedidos"}


@router.get("/cache/clientes", tags=["cache"])
async def ver_cache_clientes():
    """Muestra el cache local de clientes usado para validacion cruzada."""
    items = clientes_cache.all()
    return {"count": len(items), "items": items}
