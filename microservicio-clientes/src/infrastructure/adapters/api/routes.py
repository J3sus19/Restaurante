from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import logging

from src.domain.models.cliente import Cliente
from src.application.services import (
    CrearClienteService,
    ObtenerClientesService,
    ActualizarClienteService,
    EliminarClienteService
)
from src.infrastructure.adapters.repository.postgres_client_repo import PostgresClientRepository

logger = logging.getLogger(__name__)


# Schemas Pydantic
class ClienteRequest(BaseModel):
    """Schema para crear/actualizar cliente"""
    nombre: str
    cel: str
    email: EmailStr


class ClienteResponse(BaseModel):
    """Schema para respuesta de cliente"""
    id: str
    nombre: str
    cel: str
    email: str

    class Config:
        from_attributes = True


# Router
router = APIRouter(prefix="/clientes", tags=["clientes"])


# Inyecciones de dependencia
async def get_repository(request: Request):
    """Entrega repositorio con sesion async por request."""
    session_factory = request.app.state.async_session_factory
    async with session_factory() as session:
        yield PostgresClientRepository(session)


def get_publisher(request: Request):
    """Entrega publisher inicializado en startup."""
    return request.app.state.publisher


def get_crear_cliente_service(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
) -> CrearClienteService:
    """Obtiene el servicio para crear clientes"""
    return CrearClienteService(repository, publisher)


def get_obtener_clientes_service(repository=Depends(get_repository)) -> ObtenerClientesService:
    """Obtiene el servicio para obtener clientes"""
    return ObtenerClientesService(repository)


def get_actualizar_cliente_service(repository=Depends(get_repository)) -> ActualizarClienteService:
    """Obtiene el servicio para actualizar clientes"""
    return ActualizarClienteService(repository)


def get_eliminar_cliente_service(repository=Depends(get_repository)) -> EliminarClienteService:
    """Obtiene el servicio para eliminar clientes"""
    return EliminarClienteService(repository)


# Endpoints
@router.post("", response_model=ClienteResponse, status_code=201)
async def crear_cliente(
    cliente_data: ClienteRequest,
    service: CrearClienteService = Depends(get_crear_cliente_service)
) -> ClienteResponse:
    """
    Crea un nuevo cliente.
    
    El cliente se publica a la cola de RabbitMQ y es procesado de forma asíncrona.
    """
    try:
        cliente = await service.ejecutar(
            nombre=cliente_data.nombre,
            cel=cliente_data.cel,
            email=cliente_data.email
        )
        return ClienteResponse(**cliente.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creando cliente: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("", response_model=List[ClienteResponse])
async def obtener_clientes(
    service: ObtenerClientesService = Depends(get_obtener_clientes_service)
) -> List[ClienteResponse]:
    """Obtiene todos los clientes"""
    try:
        clientes = await service.obtener_todos()
        return [ClienteResponse(**cliente.to_dict()) for cliente in clientes]
    except Exception as e:
        logger.error(f"Error obteniendo clientes: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/{cliente_id}", response_model=ClienteResponse)
async def obtener_cliente(
    cliente_id: str,
    service: ObtenerClientesService = Depends(get_obtener_clientes_service)
) -> ClienteResponse:
    """Obtiene un cliente por ID"""
    try:
        cliente = await service.obtener_por_id(cliente_id)
        if not cliente:
            raise HTTPException(status_code=404, detail=f"Cliente {cliente_id} no encontrado")
        return ClienteResponse(**cliente.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo cliente: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.put("/{cliente_id}", response_model=ClienteResponse)
async def actualizar_cliente(
    cliente_id: str,
    cliente_data: ClienteRequest,
    service: ActualizarClienteService = Depends(get_actualizar_cliente_service)
) -> ClienteResponse:
    """Actualiza un cliente"""
    try:
        cliente = await service.ejecutar(
            cliente_id=cliente_id,
            nombre=cliente_data.nombre,
            cel=cliente_data.cel,
            email=cliente_data.email
        )
        return ClienteResponse(**cliente.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error actualizando cliente: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.delete("/{cliente_id}", status_code=204)
async def eliminar_cliente(
    cliente_id: str,
    service: EliminarClienteService = Depends(get_eliminar_cliente_service)
):
    """Elimina un cliente"""
    try:
        resultado = await service.ejecutar(cliente_id)
        if not resultado:
            raise HTTPException(status_code=404, detail=f"Cliente {cliente_id} no encontrado")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error eliminando cliente: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "clientes"}
