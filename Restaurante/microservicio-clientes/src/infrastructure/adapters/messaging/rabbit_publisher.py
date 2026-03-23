import json
import logging
import aio_pika
from typing import Optional

logger = logging.getLogger(__name__)


class RabbitMQPublisher:
    """
    Adaptador para publicar mensajes a RabbitMQ.
    Se encarga de enviar eventos de clientes a la cola.
    """

    def __init__(self, rabbitmq_url: str, exchange_name: str):
        self.rabbitmq_url = rabbitmq_url
        self.exchange_name = exchange_name
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self.exchange: Optional[aio_pika.Exchange] = None

    async def connect(self):
        """Establece conexión con RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
            self.channel = await self.connection.channel()
            self.exchange = await self.channel.declare_exchange(
                self.exchange_name,
                aio_pika.ExchangeType.DIRECT,
                durable=True
            )
            logger.info(f"Conectado a RabbitMQ: {self.exchange_name}")
        except Exception as e:
            logger.error(f"Error conectando a RabbitMQ: {str(e)}")
            raise

    async def disconnect(self):
        """Cierra la conexión con RabbitMQ"""
        try:
            if self.connection:
                await self.connection.close()
                logger.info("Desconectado de RabbitMQ")
        except Exception as e:
            logger.error(f"Error desconectando de RabbitMQ: {str(e)}")

    async def publish(self, message: dict, routing_key: str):
        """
        Publica un mensaje a RabbitMQ.
        
        Args:
            message: Diccionario con el mensaje
            routing_key: Clave de enrutamiento del mensaje
        """
        try:
            if not self.channel:
                await self.connect()

            message_body = json.dumps(message).encode()
            message_obj = aio_pika.Message(
                body=message_body,
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            )
            
            await self.exchange.publish(message_obj, routing_key=routing_key)
            logger.info(f"Mensaje publicado a {self.exchange_name} con clave {routing_key}: {message}")
        except Exception as e:
            logger.error(f"Error publicando mensaje: {str(e)}")
            raise

    async def publish_cliente_creado(self, cliente_data: dict):
        """Publica evento cuando se crea un cliente"""
        await self.publish(
            {
                "evento": "cliente_creado",
                "data": cliente_data
            },
            routing_key="cliente.creado"
        )
