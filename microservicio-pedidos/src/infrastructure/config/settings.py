import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Configuración global para el microservicio de Pedidos.
    Lee las variables de entorno y proporciona valores por defecto.
    """

    # Base de datos MySQL
    DATABASE_URL: str = os.getenv(
        "PEDIDOS_DB_URL",
        "mysql+aiomysql://root:password@localhost:3306/pedidos_db"
    )
    
    # RabbitMQ
    RABBITMQ_URL: str = os.getenv(
        "RABBITMQ_URL",
        "amqp://guest:guest@localhost:5672/%2f"
    )
    RABBITMQ_EXCHANGE: str = "pedidos_exchange"
    RABBITMQ_QUEUE: str = "pedidos_queue"
    RABBITMQ_ROUTING_KEY: str = "pedido.creado"

    # Eventos de clientes para cache local en pedidos
    CLIENTES_EXCHANGE: str = "clientes_exchange"
    CLIENTES_CACHE_QUEUE: str = "pedidos_clientes_cache_queue"
    CLIENTES_ROUTING_KEY: str = "cliente.creado"
    
    # API
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", 8002))
    API_TITLE: str = "Microservicio Pedidos"
    API_VERSION: str = "1.0.0"
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
