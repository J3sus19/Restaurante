import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Configuración global para el microservicio de Clientes.
    Lee las variables de entorno y proporciona valores por defecto.
    """

    # Base de datos PostgreSQL
    DATABASE_URL: str = os.getenv(
        "CLIENTES_DB_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/clientes_db"
    )
    
    # RabbitMQ
    RABBITMQ_URL: str = os.getenv(
        "RABBITMQ_URL",
        "amqp://guest:guest@localhost:5672/%2f"
    )
    RABBITMQ_EXCHANGE: str = "clientes_exchange"
    RABBITMQ_QUEUE: str = "clientes_queue"
    RABBITMQ_ROUTING_KEY: str = "cliente.creado"
    
    # API
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", 8001))
    API_TITLE: str = "Microservicio Clientes"
    API_VERSION: str = "1.0.0"
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
