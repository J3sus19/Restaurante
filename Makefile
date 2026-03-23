.PHONY: help setup build up down logs restart clean test build-prod

# Variables
DOCKER_COMPOSE = "/mnt/c/Program Files/Docker/Docker/resources/bin/docker-compose"
PYTHON_CLIENTES = python -m uvicorn microservicio-clientes.src.main:app
PYTHON_PEDIDOS = python -m uvicorn microservicio-pedidos.src.main:app

help: ## Muestra esta ayuda
	@echo "🍽️  Microservicios de Restaurante - Comandos disponibles"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-30s\033[0m %s\n", $$1, $$2}'

setup: ## Configura el proyecto por primera vez
	@echo "Configura y arranca con: docker compose up --build -d"

build: ## Construye las imágenes Docker
	@echo "🔨 Construyendo imágenes Docker..."
	$(DOCKER_COMPOSE) build

build-prod: ## Construye imágenes para producción
	@echo "🔨 Construyendo imágenes para producción..."
	$(DOCKER_COMPOSE) build --no-cache

up: ## Inicia todos los servicios
	@echo "🚀 Iniciando servicios..."
	$(DOCKER_COMPOSE) up -d
	@echo "✅ Servicios iniciados"
	@echo "URLs:"
	@echo "  Clientes: http://localhost:8001"
	@echo "  Pedidos:  http://localhost:8002"
	@echo "  RabbitMQ: http://localhost:15672 (guest:guest)"

down: ## Detiene todos los servicios
	@echo "🛑 Deteniendo servicios..."
	$(DOCKER_COMPOSE) down
	@echo "✅ Servicios detenidos"

logs: ## Ver logs en tiempo real
	$(DOCKER_COMPOSE) logs -f

logs-clientes: ## Ver logs del microservicio de clientes
	$(DOCKER_COMPOSE) logs -f clientes

logs-pedidos: ## Ver logs del microservicio de pedidos
	$(DOCKER_COMPOSE) logs -f pedidos

logs-rabbitmq: ## Ver logs de RabbitMQ
	$(DOCKER_COMPOSE) logs -f rabbitmq

logs-postgres: ## Ver logs de PostgreSQL
	$(DOCKER_COMPOSE) logs -f postgres

logs-mysql: ## Ver logs de MySQL
	$(DOCKER_COMPOSE) logs -f mysql

ps: ## Muestra el estado de los servicios
	$(DOCKER_COMPOSE) ps

restart: ## Reinicia todos los servicios
	@echo "🔄 Reiniciando servicios..."
	$(DOCKER_COMPOSE) restart
	@echo "✅ Servicios reiniciados"

clean: ## Limpia los contenedores y volúmenes
	@echo "🧹 Limpiando..."
	$(DOCKER_COMPOSE) down -v
	@echo "✅ Limpieza completada"

clean-build: ## Limpia todo y construye de nuevo
	@make clean
	@make build
	@make up

install-local: ## Instala dependencias localmente
	@echo "📦 Instalando dependencias para clientes..."
	cd microservicio-clientes && pip install -r requirements.txt
	@echo "📦 Instalando dependencias para pedidos..."
	cd microservicio-pedidos && pip install -r requirements.txt
	@echo "✅ Dependencias instaladas"

run-local-clientes: ## Ejecuta localmente el microservicio de clientes
	$(PYTHON_CLIENTES) --reload --port 8001

run-local-pedidos: ## Ejecuta localmente el microservicio de pedidos
	$(PYTHON_PEDIDOS) --reload --port 8002

shell-clientes: ## Abre una shell en el contenedor de clientes
	$(DOCKER_COMPOSE) exec clientes /bin/bash

shell-pedidos: ## Abre una shell en el contenedor de pedidos
	$(DOCKER_COMPOSE) exec pedidos /bin/bash

shell-postgres: ## Abre psql en PostgreSQL
	$(DOCKER_COMPOSE) exec postgres psql -U postgres -d clientes_db

shell-mysql: ## Abre mysql en MySQL
	$(DOCKER_COMPOSE) exec mysql mysql -u root -ppassword pedidos_db

rabbitmq-ui: ## Abre la interfaz web de RabbitMQ
	@echo "Abriendo RabbitMQ Management en http://localhost:15672"
	@echo "Credenciales: guest:guest"

health: ## Verifica la salud de los servicios
	@echo "Verificando salud de servicios..."
	@curl -s http://localhost:8001/health | python -m json.tool || echo "Clientes: ❌"
	@curl -s http://localhost:8002/health | python -m json.tool || echo "Pedidos: ❌"

conexion: ## Muestra información de conexión para pgAdmin y MySQL Workbench
	@echo "PostgreSQL -> host: localhost, port: 5432, db: clientes_db, user: postgres, pass: postgres"
	@echo "MySQL      -> host: localhost, port: 3306, db: pedidos_db, user: root, pass: password"
	@echo "RabbitMQ   -> host: localhost, amqp: 5672, ui: 15672, user/pass: guest/guest"

test-api-clientes: ## Prueba el API de clientes
	@echo "POST /clientes (crear)"
	@curl -X POST http://localhost:8001/clientes \
		-H "Content-Type: application/json" \
		-d '{"nombre":"Juan","cel":"+34912345678","email":"juan@example.com"}' | python -m json.tool
	@echo ""
	@echo "GET /clientes (obtener todos)"
	@curl http://localhost:8001/clientes | python -m json.tool

test-api-pedidos: ## Prueba el API de pedidos
	@echo "POST /pedidos (crear)"
	@curl -X POST http://localhost:8002/pedidos \
		-H "Content-Type: application/json" \
		-d '{"descripcion":"Comida mesa 1","nombre_pedido":"Hamburguesa","cantidad":2,"precio":8.50,"cliente_id":"test-id"}' | python -m json.tool
	@echo ""
	@echo "GET /pedidos (obtener todos)"
	@curl http://localhost:8002/pedidos | python -m json.tool

.DEFAULT_GOAL := help
