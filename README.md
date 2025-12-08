# 🔮 Needful Things (Loja do Sr. Lucius)

Bem-vindo à demonstração técnica da **Needful Things**, uma aplicação Full-Stack projetada para ensinar conceitos de **Observabilidade (Tracing/Metrics)**, **Machine Learning** e **Arquitetura em Kubernetes**.

---

## 🏗️ Arquitetura

O projeto simula um e-commerce de itens amaldiçoados, composto por:

-   **Frontend:** Next.js + Tailwind CSS (Interface Moderna).
-   **Backend:** FastAPI (Python) + SQLAlchemy.
-   **Banco de Dados:** PostgreSQL (Persistência de vendas e usuários).
-   **Observabilidade:** OpenTelemetry (Tracing Distribuído e Métricas Prometheus).

---

## 🚀 Como Rodar (Quickstart)

Pré-requisitos: `docker` e `docker compose`.

### 1. Subir o Ambiente
```bash
make up
```
*Acesse a loja em: [http://localhost:3000](http://localhost:3000)*
*API Backend em: [http://localhost:8000/docs](http://localhost:8000/docs)*

### 2. Popular o Banco de Dados (Seed)
O banco sobe vazio. Para criar 500 usuários brasileiros e os produtos:
```bash
make seed
```

### 3. Gerar Massa de Dados (Simulação)
Para gerar tráfego e popular as métricas:
1.  Vá até o Frontend.
2.  Clique em **"Buy Now"** nos produtos.
3.  Ou clique em **"Simulate Black Friday"** no rodapé para simular carga.

---

## 📊 Métricas de Negócio (KPIs)

O sistema expõe métricas em `http://localhost:8000/metrics` prontas para serem raspadas pelo Prometheus.

| Métrica | Tipo | Descrição | Labels Importantes |
| :--- | :--- | :--- | :--- |
| `needful_orders_total` | Counter | Total de itens vendidos. | `region` (Região do comprador), `product_name`, `status`. |
| `needful_revenue_total` | Counter | Faturamento total acumulado (R$). | `category`, `region`. |
| `needful_curse_load_total` | Counter | Nível total de maldição liberado no mundo. | `product_name`. |
| `needful_order_duration_seconds` | Histogram | Tempo de resposta da transação (performance). | `status`. |

### 📈 Queries Poderosas (PromQL)

Use estas queries para montar seu Dashboard no Grafana:

**1. Faturamento por Região** (Quem gasta mais?)
```promql
sum(needful_revenue_total) by (region)
```

**2. Taxa de Erro em Tempo Real** (% de falhas)
```promql
(sum(rate(needful_orders_total{status="failed"}[5m])) / sum(rate(needful_orders_total[5m]))) * 100
```

**3. Top 3 Produtos Mais Populares**
```promql
topk(3, sum(rate(needful_orders_total[1h])) by (product_name))
```

**4. Latência do Backend (P99)**
```promql
histogram_quantile(0.99, sum(rate(needful_order_duration_seconds_bucket[5m])) by (le))
```

**5. Intensidade de Maldições Liberadas**
```promql
rate(needful_curse_load_total[1m])
```

---

## 🧪 Machine Learning (Dataset)

O projeto gera datasets ricos para aulas de ML.
-   **Tabela `users`:** Contém `lat`, `long`, `state` e `region` de 500 usuários reais espalhados pelo Brasil.
-   **Bias (Viés):** O gerador de dados (seed) cria padrões intencionais:
    -   Região **Sul** compra mais *Microscópios*.
    -   Região **Nordeste** compra mais *Tênis de Corrida*.
    
Isso permite treinar modelos de **Classificação** ou **Clustering** para detectar esses padrões regionais.

---

## 🛠️ Comandos Úteis (Makefile)

| Comando | Função |
| :--- | :--- |
| `make up` | Sobe toda a stack. |
| `make seed` | Reseta e popula o banco de dados. |
| `make logs` | Vê os logs de todos os containers. |
| `make down` | Para a aplicação. |
| `make destroy` | Apaga tudo (containers e volumes). |
| `make push REGISTRY=user` | Envia imagens para o Docker Hub. |

---

## 📂 Estrutura de Pastas

```
.
├── backend/            # API FastAPI
│   ├── main.py         # Endpoints e Lógica
│   ├── models.py       # Esquema do Banco (SQLAlchemy)
│   ├── seed.py         # Gerador de Dados
│   └── telemetry.py    # Configuração OpenTelemetry
├── frontend/           # Next.js App
├── k8s/                # Manifestos Kubernetes (Deployment, HPA)
├── docker-compose.yml  # Orquestração Local
└── Makefile            # Automação
```

---
*Developed by Needful Things Inc. "Satisfaction Guaranteed (or your soul back)."*
