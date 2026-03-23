import json
import logging
import aio_pika
from typing import Callable, Optional

logger = logging.getLogger(__name__)


class RabbitMQConsumer:
    """
    Adaptador para consumir mensajes de RabbitMQ.
    Se encarga de escuchar eventos de clientes desde la cola.
    """

    def __init__(self, rabbitmq_url: str, exchange_name: str, queue_name: str, routing_key: str):
        self.rabbitmq_url = rabbitmq_url
        self.exchange_name = exchange_name
        self.queue_name = queue_name
        self.routing_key = routing_key
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self.queue: Optional[aio_pika.Queue] = None

    async def connect(self):
        """Establece conexión con RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
            self.channel = await self.connection.channel()
            
            # Declarar exchange
            exchange = await self.channel.declare_exchange(
                self.exchange_name,
                aio_pika.ExchangeType.DIRECT,
                durable=True
            )
            
            # Declarar queue
            self.queue = await self.channel.declare_queue(
                self.queue_name,
                durable=True
            )
            
            # Bind queue a exchange
            await self.queue.bind(exchange, routing_key=self.routing_key)
            
            logger.info(f"Consumidor conectado para {self.queue_name}")
        except Exception as e:
            logger.error(f"Error conectando a RabbitMQ: {str(e)}")
            raise

    async def consume(self, callback: Callable):
        """
        Inicia el consumo de mensajes.
        
        Args:
            callback: Función async que procesa cada mensaje
        """
        try:
            if not self.queue:
                await self.connect()

            async with self.queue.iterator() as queue_iter:
                async for message in queue_iter:
                    async with message.process():
                        try:
                            data = json.loads(message.body.decode())
                            logger.info(f"Mensaje recibido: {data}")
                            await callback(data)
                        except Exception as e:
                            logger.error(f"Error procesando mensaje: {str(e)}")
        except Exception as e:
            logger.error(f"Error en consumer: {str(e)}")
            raise

    async def disconnect(self):
        """Cierra la conexión con RabbitMQ"""
        try:
            if self.connection:
                await self.connection.close()
                logger.info("Consumidor desconectado de RabbitMQ")
        except Exception as e:
            logger.error(f"Error desconectando: {str(e)}")
