# Makefile para Needful Things
# Defina seu usuário do Docker Hub/Registry aqui ou passe via linha de comando
# Ex: make push REGISTRY=meu-usuario
REGISTRY ?= needfulthings
TAG ?= latest

# Detecta o comando docker compose (V2 ou V1)
DOCKER_COMPOSE := $(shell command -v docker-compose 2> /dev/null || echo "docker compose")

.PHONY: help up down destroy logs build push data shell-backend

help: ## Mostra os comandos disponíveis
	@echo "🔮 Needful Things - Comandos Mágicos"
	@echo "-----------------------------------"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "\033[36m%%-15s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## Sobe todo o ambiente (Backend + Frontend) em background
	$(DOCKER_COMPOSE) up --build -d
	@echo "🚀 Loja aberta em: http://localhost:3000"
	@echo "📡 API rodando em: http://localhost:8000"

down: ## Para e remove os containers
	$(DOCKER_COMPOSE) down

destroy: ## Destrói tudo: containers, volumes e imagens locais criadas
	$(DOCKER_COMPOSE) down -v --rmi local

logs: ## Acompanha os logs de todos os serviços
	$(DOCKER_COMPOSE) logs -f

build: ## Apenas constrói as imagens sem subir
	$(DOCKER_COMPOSE) build

data: ## Gera dados históricos de vendas (CSV antigo)
	@echo "🎲 Gerando dados históricos de vendas (CSV)..."
	$(DOCKER_COMPOSE) exec -T backend python data_gen.py
	@echo "✅ Dados gerados em data/sales_history.csv"

seed: ## Popula o Banco de Dados (Postgres) com Usuários e Produtos
	@echo "🌱 Semeando o Banco de Dados..."
	$(DOCKER_COMPOSE) exec -T backend python seed.py
	@echo "✅ Banco populado com sucesso!"

shell-backend: ## Abre um shell interativo dentro do backend
	$(DOCKER_COMPOSE) exec backend /bin/bash

push: build ## Tag e Push das imagens para o Registry (use REGISTRY=user)
	@echo "📦 Preparando push para: $(REGISTRY)"
	# Taggeando imagens baseadas nos nomes padrão do docker-compose
	docker tag needfulthings-backend:latest $(REGISTRY)/needful-backend:$(TAG)
	docker tag needfulthings-frontend:latest $(REGISTRY)/needful-frontend:$(TAG)
	# Push
	docker push $(REGISTRY)/needful-backend:$(TAG)
	docker push $(REGISTRY)/needful-frontend:$(TAG)

