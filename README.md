# Microservicios Restaurante

Proyecto con dos microservicios (Clientes y Pedidos) usando FastAPI, RabbitMQ, PostgreSQL y MySQL.

## Resumen funcional

1. Clientes (puerto 8001)
- CRUD de clientes.
- Publica eventos por RabbitMQ.
- Persiste clientes en PostgreSQL.

2. Pedidos (puerto 8002)
- CRUD de pedidos.
- Publica eventos por RabbitMQ.
- Persiste pedidos en MySQL.
- Mantiene cache local en memoria con clientes sincronizados por eventos.
- Valida cliente_id contra cache antes de aceptar pedidos.

## Arquitectura y flujo

1. Clientes -> RabbitMQ -> PostgreSQL
- API recibe POST /clientes.
- Se publica evento cliente_creado.
- Consumidor de clientes guarda en PostgreSQL.

2. Pedidos -> RabbitMQ -> MySQL
- API recibe POST /pedidos.
- Valida que cliente_id exista en cache local.
- Si existe, publica evento pedido_creado.
- Consumidor de pedidos guarda en MySQL.

3. Cache en pedidos
- Pedidos consume eventos cliente_creado desde clientes_exchange.
- Actualiza cache local en memoria.
- Endpoint para inspeccion: GET /pedidos/cache/clientes.

## Requisitos

1. Docker Desktop encendido.
2. Docker Compose disponible.
3. Estar en esta carpeta:

```bash
cd /mnt/c/Users/1150070020/Downloads/restaurante/restaurante
```

## Levantar todo

```bash
docker compose up --build -d
```

Ver estado:

```bash
docker compose ps
```

Ver logs:

```bash
docker compose logs -f
```

## Endpoints principales

1. Clientes
- Base URL: http://localhost:8001
- Health: GET /health
- Docs: http://localhost:8001/docs
- CRUD: /clientes

2. Pedidos
- Base URL: http://localhost:8002
- Health: GET /health
- Docs: http://localhost:8002/docs
- CRUD: /pedidos
- Cache clientes: GET /pedidos/cache/clientes

## Prueba rapida paso a paso

1. Verificar health

```bash
curl http://localhost:8001/health
curl http://localhost:8002/health
```

2. Crear cliente

```bash
curl -X POST http://localhost:8001/clientes \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan Perez","cel":"3001234567","email":"juan.test@example.com"}'
```

3. Ver cache en pedidos (esperar 2-3 segundos)

```bash
curl http://localhost:8002/pedidos/cache/clientes
```

4. Crear pedido con cliente valido

```bash
curl -X POST http://localhost:8002/pedidos \
  -H "Content-Type: application/json" \
  -d '{"descripcion":"Pizza grande","nombre_pedido":"Pizza","cantidad":2,"precio":12.5,"cliente_id":"AQUI_UUID_CLIENTE"}'
```
3d893d57-f42c-4e55-8f97-2e1d39432753


curl -X POST http://localhost:8002/pedidos \
  -H "Content-Type: application/json" \
  -d '{"descripcion":"Pizza grande","nombre_pedido":"Pizza","cantidad":2,"precio":12.5,"cliente_id":"3d893d57-f42c-4e55-8f97-2e1d39432753"}'


curl -X POST http://localhost:8002/pedidos \
  -H "Content-Type: application/json" \
  -d '{"descripcion":"Pizza grande","nombre_pedido":"Tacos","cantidad":3,"precio":22.5,"cliente_id":"6d98ab6b-d9d1-4cbe-85e2-6e338bdb8e82"}'


6d98ab6b-d9d1-4cbe-85e2-6e338bdb8e82


5. Listar pedidos

```bash
curl http://localhost:8002/pedidos
```

6. Prueba negativa de validacion por cache

```bash
curl -X POST http://localhost:8002/pedidos \
  -H "Content-Type: application/json" \
  -d '{"descripcion":"Invalido","nombre_pedido":"Test","cantidad":1,"precio":5,"cliente_id":"cliente-fake"}'
```

Esperado: error indicando que cliente_id no existe en cache local.

## Como ver PostgreSQL desde terminal

Entrar interactivo:

```bash
docker compose exec postgres psql -U postgres -d clientes_db
```

Dentro de psql:

```sql
\dt
SELECT * FROM clientes;
\q
```

Consulta directa:

```bash
docker compose exec postgres psql -U postgres -d clientes_db -c "SELECT * FROM clientes;"
```

## Como ver MySQL desde terminal

Entrar interactivo:

```bash
docker compose exec mysql mysql -uroot -ppassword pedidos_db
```

Dentro de mysql:

```sql
SHOW TABLES;
SELECT * FROM pedidos;
exit
```

Consulta directa:

```bash
docker compose exec mysql mysql -uroot -ppassword pedidos_db -e "SELECT * FROM pedidos;"
```

## Como ver la cache de clientes

La cache no es una base externa: es memoria local del microservicio pedidos.

```bash
curl http://localhost:8002/pedidos/cache/clientes
```

En PowerShell:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:8002/pedidos/cache/clientes | Select-Object -ExpandProperty Content
```

Respuesta esperada:

```json
{
  "count": 1,
  "items": [
    {
      "id": "...",
      "nombre": "Juan Perez",
      "cel": "3001234567",
      "email": "juan.test@example.com"
    }
  ]
}
```

## RabbitMQ

1. Broker AMQP: localhost:5672
2. UI de administracion: http://localhost:15672
3. Usuario: guest
4. Password: guest

## Apagar y limpiar

Detener contenedores:

```bash
docker compose down
```

Detener y borrar volumenes:

```bash
docker compose down -v
```

## Solucion de problemas

1. APIs reinician al inicio
- Revisa logs: docker compose logs -f clientes pedidos rabbitmq
- Espera que rabbitmq aparezca healthy.

2. Error al crear pedido por cliente no cacheado
- Crea cliente en 8001.
- Espera 2-3 segundos.
- Verifica cache en /pedidos/cache/clientes.

3. No abre Docker
- Inicia Docker Desktop y vuelve a ejecutar docker compose up --build -d.

### Ejecutar localmente sin Docker
Primero asegúrate de que PostgreSQL, MySQL y RabbitMQ estén corriendo:
```bash
# Desde el root del proyecto
python -m uvicorn microservicio-clientes.src.main:app --reload --port 8001
python -m uvicorn microservicio-pedidos.src.main:app --reload --port 8002
```

## 🧪 Pruebas del Proyecto

### Pruebas Automáticas Completas

Ejecuta todas las pruebas del sistema con un solo comando:

```bash
# Pruebas completas (recomendado)
make test
```

Esto probará:
- ✅ **Health checks** de las APIs
- ✅ **Creación de cliente** (se guarda en PostgreSQL vía RabbitMQ)
- ✅ **Creación de pedido** (se guarda en MySQL vía RabbitMQ)
- ✅ **Verificación de datos** en ambas bases de datos
- ✅ **Endpoints GET** para obtener todos los registros
- ✅ **Estado de RabbitMQ** (colas y conexiones)

### Pruebas Manuales Paso a Paso

#### 1. Verificar Servicios
```bash
make ps
# o
docker-compose ps
```

#### 2. Health Checks
```bash
# API Clientes
curl http://localhost:8001/health

# API Pedidos
curl http://localhost:8002/health
```

#### 3. Crear Cliente
```bash
curl -X POST http://localhost:8001/clientes \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "María García",
    "cel": "+34987654321",
    "email": "maria@example.com"
  }'
```

#### 4. Crear Pedido
```bash
curl -X POST http://localhost:8002/pedidos \
  -H "Content-Type: application/json" \
  -d '{
    "descripcion": "Pizza familiar con extra queso",
    "nombre_pedido": "Pizza",
    "cantidad": 1,
    "precio": 15.99,
    "cliente_id": "ID_DEL_CLIENTE_ANTERIOR"
  }'
```

#### 5. Ver Datos en Bases de Datos
```bash
# PostgreSQL (Clientes)
docker-compose exec postgres psql -U postgres -d clientes_db -c "SELECT * FROM clientes;"

# MySQL (Pedidos)
docker-compose exec mysql mysql -u root -ppassword pedidos_db -e "SELECT * FROM pedidos;"
```

#### 6. Verificar RabbitMQ
```bash
# Acceder a la interfaz web: http://localhost:15672 (guest:guest)
# O desde terminal:
docker-compose exec rabbitmq rabbitmqctl list_queues
```

### Pruebas con pgAdmin y MySQL Workbench

1. **Configura las conexiones** usando `make conexion`
2. **Ejecuta las APIs** para crear datos
3. **Refresca las tablas** en las herramientas GUI para ver los datos

### Limpiar Datos de Prueba

```bash
make test-cleanup
```

## 📊 Monitoreo

### Logs
```bash
# Ver todos los logs
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f clientes
docker-compose logs -f pedidos
docker-compose logs -f rabbitmq
```

### Métricas
Todos los servicios tienen endpoints `/health` para verificar disponibilidad.

## 🔍 Validaciones

### Cliente
- nombre: No puede estar vacío
- cel: No puede estar vacío
- email: Debe ser un email válido

### Pedido
- descripcion: No puede estar vacía
- nombre_pedido: Máximo 10 caracteres
- cantidad: Debe ser mayor a 0
- precio: No puede ser negativo
- cliente_id: Requerido

## 🛑 Detener los servicios

```bash
docker-compose down

# Con volúmenes (elimina datos)
docker-compose down -v
```

## 📚 Tecnologías Utilizadas

- **Backend**: Python 3.12
- **Framework Web**: FastAPI 0.104.1
- **Servidor ASGI**: Uvicorn 0.24.0
- **Validación**: Pydantic 2.4.2
- **ORM**: SQLAlchemy 2.0.23
- **Base de datos PostgreSQL**: asyncpg (driver async)
- **Base de datos MySQL**: aiomysql (driver async)
- **Mensajería**: RabbitMQ con aio-pika
- **Containerización**: Docker + Docker Compose
- **Logging**: Python logging estándar

## 🤝 Arquitectura Beneficios

✅ **Desacoplamiento**: Cambiar BD sin afectar la lógica de negocio
✅ **Testabilidad**: Fácil crear tests unitarios sin dependencias externas
✅ **Mantenibilidad**: Código organizado por capas
✅ **Escalabilidad**: Fácil agregar nuevos adaptadores o servicios
✅ **Independencia**: Cada microservicio es independiente

