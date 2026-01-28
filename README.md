# 🔮 Needful Things (Loja do Sr. Lucius)

Bem-vindo à demonstração técnica da **Needful Things**, uma aplicação Full-Stack projetada para ensinar conceitos de **Observabilidade**, **Machine Learning** e **Arquitetura em Kubernetes**.

**Agora com integração completa ao New Relic APM!**

---

## 🏗️ Arquitetura

O projeto simula um e-commerce de itens amaldiçoados, composto por:

- **Frontend:** Next.js 16 + React 19 + Tailwind CSS
- **Backend:** FastAPI (Python 3.11) + SQLAlchemy
- **Banco de Dados:** PostgreSQL 15
- **Observabilidade:** New Relic APM (Tracing Distribuído, Métricas Customizadas, Custom Events)
- **Infraestrutura:** Docker Compose (local) / Kubernetes (produção)

---

## 🚀 Como Rodar (Quickstart)

### Pré-requisitos
- `docker` e `docker compose`
- Licença do New Relic (opcional, mas recomendado)

### 1. Configurar Variáveis de Ambiente

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite com sua chave do New Relic
nano .env
```

### 2. Subir o Ambiente

```bash
make up
# ou
docker-compose up -d --build
```

**Acesse:**
- 🛒 **Loja:** [http://localhost:3000](http://localhost:3000)
- 📡 **API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- 📊 **Demo Scenarios:** [http://localhost:8000/demo/scenarios](http://localhost:8000/demo/scenarios)

### 3. Popular o Banco de Dados

```bash
make seed
# ou
docker exec needful-backend python seed.py
```

---

## 🎮 Executando Demos para New Relic

O projeto inclui um script completo para gerar dados de demonstração.

### Script de Demo

```bash
# Executar todos os cenários
./scripts/run_demo.sh

# Executar cenário específico
./scripts/run_demo.sh chaos      # Chaos Engineering
./scripts/run_demo.sh regional   # Análise Regional
./scripts/run_demo.sh load       # Teste de Carga
./scripts/run_demo.sh business   # Métricas de Negócio
./scripts/run_demo.sh product    # Analytics de Produtos

# Modos de intensidade
./scripts/run_demo.sh quick      # Demo rápido (~90 requests)
./scripts/run_demo.sh full       # Demo completo (~475 requests)
```

### Cenários de Demonstração

| Cenário | Descrição | Features do New Relic |
|---------|-----------|----------------------|
| **Chaos Engineering** | Injeção de falhas aleatórias | Error Analytics, Alerts, Distributed Tracing |
| **Regional Analysis** | Segmentação geográfica | Custom Events, NRQL, Dashboards |
| **Load Testing** | Simulação Black Friday | APM Overview, Throughput, Apdex |
| **Business Metrics** | Receita e pedidos | Custom Metrics, KPI Dashboards |
| **Product Analytics** | Níveis de maldição | Histograms, Faceted Analysis |

---

## 📊 Métricas e Eventos (New Relic)

### Custom Events

| Evento | Descrição | Atributos Principais |
|--------|-----------|---------------------|
| `NeedfulOrder` | Evento de compra | `status`, `region`, `product_name`, `price`, `curse_level` |
| `CurseReleased` | Maldição liberada | `product_name`, `curse_level`, `victim_region` |
| `CatalogView` | Visualização do catálogo | `product_count`, `action` |
| `SimulationTriggered` | Simulação iniciada | `simulation_type`, `intensity` |

### Custom Metrics

| Métrica | Tipo | Descrição |
|---------|------|-----------|
| `Custom/needful_orders_total` | Counter | Total de pedidos |
| `Custom/needful_revenue_total` | Counter | Receita total (BRL) |
| `Custom/needful_curse_load_total` | Counter | Carga de maldição |
| `Custom/needful_order_duration_seconds` | Gauge | Duração da transação |

### Tags Disponíveis

O sistema inclui 30+ tags para segmentação:

**Negócio:** `region`, `state`, `market_segment`, `product.category`, `price.tier`

**Técnico:** `service.name`, `service.framework`, `environment`, `deployment.type`

**Demo:** `demo.scenario`, `chaos.enabled`, `curse.severity`

📖 **Guia completo:** [docs/NEW_RELIC_TAGS_GUIDE.md](docs/NEW_RELIC_TAGS_GUIDE.md)

---

## 📈 Queries NRQL (Exemplos)

### Métricas de Negócio

```sql
-- Receita por região
SELECT sum(price) FROM NeedfulOrder
WHERE status = 'success'
FACET region SINCE 1 hour ago

-- Top produtos
SELECT count(*), sum(price) FROM NeedfulOrder
FACET product_name SINCE 1 day ago

-- Taxa de erro
SELECT percentage(count(*), WHERE status = 'failed')
FROM NeedfulOrder SINCE 1 hour ago
```

### Análise Regional

```sql
-- Pedidos por estado
SELECT count(*) FROM NeedfulOrder
FACET state SINCE 1 hour ago

-- Segmento de mercado
SELECT count(*), average(price) FROM NeedfulOrder
FACET market_segment SINCE 1 day ago
```

### Chaos Engineering

```sql
-- Erros do Chaos Monkey
SELECT count(*) FROM NeedfulOrder
WHERE error = 'chaos_monkey'
FACET `chaos.fail_probability` SINCE 1 hour ago

-- Impacto nas regiões
SELECT count(*) FROM NeedfulOrder
WHERE status = 'failed'
FACET region, error SINCE 1 hour ago
```

### Curse Analytics

```sql
-- Carga de maldição por produto
SELECT sum(curse_level) FROM CurseReleased
FACET product_name SINCE 1 day ago

-- Maldições ao longo do tempo
SELECT sum(curse_level) FROM CurseReleased
TIMESERIES 5 minutes SINCE 1 hour ago
```

---

## 🧪 Machine Learning (Dataset)

O projeto gera datasets ricos para aulas de ML:

- **Tabela `users`:** 500 usuários com `lat`, `long`, `state`, `region`
- **Bias Regional:**
  - Região **Sul** compra mais *Microscópios*
  - Região **Nordeste** compra mais *Tênis de Corrida*

Ideal para treinar modelos de **Classificação** e **Clustering**.

---

## 🛠️ Comandos Úteis

| Comando | Função |
|---------|--------|
| `make up` | Sobe toda a stack |
| `make seed` | Popula o banco de dados |
| `make logs` | Logs de todos os containers |
| `make down` | Para a aplicação |
| `make destroy` | Remove containers e volumes |
| `./scripts/run_demo.sh` | Executa demo para New Relic |
| `./scripts/run_demo.sh help` | Ajuda do script de demo |

---

## 📂 Estrutura de Pastas

```
.
├── backend/                 # API FastAPI
│   ├── main.py             # Endpoints e lógica de negócio
│   ├── models.py           # Schema do banco (SQLAlchemy)
│   ├── telemetry.py        # Configuração New Relic + Tags
│   ├── seed.py             # Gerador de dados
│   └── requirements.txt    # Dependências Python
├── frontend/               # Next.js App
│   ├── app/               # App Router
│   └── components/        # UI Components
├── k8s/                    # Manifestos Kubernetes
│   ├── deployment.yaml    # Deployments
│   ├── service.yaml       # Services
│   ├── hpa.yaml          # Horizontal Pod Autoscaler
│   └── newrelic-secret.yaml # Secret para license key
├── scripts/               # Scripts de automação
│   └── run_demo.sh       # Runner de demos
├── docs/                  # Documentação
│   └── NEW_RELIC_TAGS_GUIDE.md # Guia de tags e NRQL
├── docker-compose.yml     # Orquestração local
├── .env.example          # Template de variáveis
└── Makefile              # Comandos de automação
```

---

## 🔑 Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `NEW_RELIC_LICENSE_KEY` | Chave de licença New Relic | (obrigatório) |
| `NEW_RELIC_APP_NAME` | Nome da aplicação | `needful-things-backend` |
| `NEW_RELIC_LOG_LEVEL` | Nível de log | `info` |
| `ENVIRONMENT` | Ambiente | `demo` |
| `DATABASE_URL` | URL do PostgreSQL | `postgresql://...` |

---

## 🚀 Deploy em Kubernetes

```bash
# Criar secret com a license key
kubectl create secret generic newrelic-secret \
  --from-literal=license-key=YOUR_LICENSE_KEY

# Aplicar manifestos
kubectl apply -f k8s/

# Verificar pods
kubectl get pods -l app=needful-backend
```

---

## 📖 Documentação Adicional

- [Guia de Tags e NRQL](docs/NEW_RELIC_TAGS_GUIDE.md) - Documentação completa de todas as tags e queries
- [API Docs](http://localhost:8000/docs) - Swagger UI interativo
- [Demo Scenarios](http://localhost:8000/demo/scenarios) - Lista de cenários via API

---

## 🤝 Contribuindo

1. Fork o repositório
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Add nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

---

*Developed by Needful Things Inc. "Satisfaction Guaranteed (or your soul back)."* 🔮
