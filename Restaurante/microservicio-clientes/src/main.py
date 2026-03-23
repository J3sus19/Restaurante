import asyncio
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from contextlib import asynccontextmanager

from src.infrastructure.config.settings import settings
from src.infrastructure.adapters.repository.postgres_client_repo import Base, PostgresClientRepository
from src.infrastructure.adapters.messaging.rabbit_publisher import RabbitMQPublisher
from src.infrastructure.adapters.messaging.rabbit_consumer import RabbitMQConsumer
from src.domain.models.cliente import Cliente
from src.application.services import CrearClienteService
from src.infrastructure.adapters.api.routes import router

# Configurar logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Variables globales
db_engine = None
async_session = None
publisher = None
consumer = None
consumer_task = None


async def init_db():
    """Inicializa la base de datos PostgreSQL"""
    global db_engine, async_session
    try:
        db_engine = create_async_engine(
            settings.DATABASE_URL,
            echo=False,
            future=True
        )
        async_session = async_sessionmaker(db_engine, expire_on_commit=False)
        
        # Crear tablas
        async with db_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("Base de datos PostgreSQL inicializada")
    except Exception as e:
        logger.error(f"Error inicializando BD: {str(e)}")
        raise


async def init_rabbitmq():
    """Inicializa la conexión con RabbitMQ"""
    global publisher, consumer
    retries = 20
    delay_seconds = 2
    for attempt in range(1, retries + 1):
        try:
            publisher = RabbitMQPublisher(
                settings.RABBITMQ_URL,
                settings.RABBITMQ_EXCHANGE
            )
            await publisher.connect()

            consumer = RabbitMQConsumer(
                settings.RABBITMQ_URL,
                settings.RABBITMQ_EXCHANGE,
                settings.RABBITMQ_QUEUE,
                settings.RABBITMQ_ROUTING_KEY
            )

            logger.info("RabbitMQ inicializado")
            return
        except Exception as e:
            logger.warning(
                "Intento %s/%s fallido conectando RabbitMQ: %s",
                attempt,
                retries,
                str(e),
            )
            if attempt == retries:
                raise
            await asyncio.sleep(delay_seconds)


async def start_consumer():
    """Inicia el consumidor de RabbitMQ"""
    global consumer_task, consumer
    try:
        async def process_mensaje(data):
            """Procesa un mensaje del consumer"""
            try:
                evento = data.get("evento")
                cliente_data = data.get("data", {})
                
                if evento == "cliente_creado":
                    # Guardar cliente en BD
                    async with async_session() as session:
                        repository = PostgresClientRepository(session)
                        cliente = Cliente.from_dict(cliente_data)
                        await repository.save(cliente)
                        logger.info(f"Cliente guardado en BD: {cliente.id}")
            except Exception as e:
                logger.error(f"Error procesando mensaje: {str(e)}")
        
        consumer_task = asyncio.create_task(consumer.consume(process_mensaje))
        logger.info("Consumidor de RabbitMQ iniciado")
    except Exception as e:
        logger.error(f"Error iniciando consumer: {str(e)}")


async def shutdown_services():
    """Cierra los servicios"""
    global consumer_task, publisher, consumer, db_engine
    try:
        if consumer_task:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
        
        if consumer:
            await consumer.disconnect()
        
        if publisher:
            await publisher.disconnect()
        
        if db_engine:
            await db_engine.dispose()
        
        logger.info("Servicios cerrados")
    except Exception as e:
        logger.error(f"Error cerrando servicios: {str(e)}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestiona el ciclo de vida de la aplicación"""
    # Startup
    try:
        await init_db()
        await init_rabbitmq()
        app.state.async_session_factory = async_session
        app.state.publisher = publisher
        await start_consumer()
    except Exception as e:
        logger.error(f"Error en startup: {str(e)}")
        raise RuntimeError("Startup fallido") from e
    
    yield
    
    # Shutdown
    await shutdown_services()


# Crear aplicación FastAPI
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan
)

# Agregar middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(router)


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "microservicio-clientes",
        "version": settings.API_VERSION
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=False
    )
