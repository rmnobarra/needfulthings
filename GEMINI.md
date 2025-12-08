# Projeto: Needful Things (Loja do Sr. Lucius)
# Contexto: Educational Demo for K8s, ML, Observability, GenAI.

Você atuará como um Arquiteto de Software Sênior e Desenvolvedor Full Stack.
Sua missão é construir o projeto "Needful Things", uma loja online inspirada em Rick and Morty, focada em observabilidade e dados para ML.

Siga as etapas abaixo sequencialmente para gerar a estrutura do projeto.

---

## ETAPA 1: Configuração do Backend e Estrutura

Crie a estrutura de pastas e o arquivo de dependências do Python.
O backend deve usar FastAPI.
As bibliotecas obrigatórias são: `fastapi`, `uvicorn`, `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-instrumentation-fastapi`, `faker`, `pandas`, `numpy`.

**Ação:**
1. Crie a pasta `backend/`.
2. Crie `backend/requirements.txt` com as libs citadas.
3. Crie `backend/Dockerfile` otimizado para Python 3.11.

---

## ETAPA 2: O Coração da Observabilidade (Instrumentation)

Precisamos de um arquivo que configure o OpenTelemetry para rastrear cada requisição com um `correlation_id`.

**Ação:**
Crie o arquivo `backend/telemetry.py`.
Este arquivo deve:
- Configurar o `TracerProvider`.
- Adicionar um `ConsoleSpanExporter` (para ver logs no stdout do K8s) e preparar para OTLP.
- Implementar uma função `setup_telemetry(app)` que instrumenta o FastAPI.
- Criar um Middleware que capture ou gere um `X-Correlation-ID` e o injete no contexto do log atual.

---

## ETAPA 3: Lógica de Negócio e Itens Amaldiçoados

Vamos definir os produtos. Eles precisam ter atributos que sirvam para ML (preço, nível de maldição, categoria).

**Ação:**
Crie o arquivo `backend/products.py`.
Gere uma lista de dicionários contendo 5 itens inspirados no episódio, ex:
1.  **Microscópio da Onisciência:** (Dá conhecimento, mas te deixa, funcionalmente, com retardo motor).
2.  **Creme de Beleza Zigerion:** (Te deixa lindo, mas atrai vespas mutantes).
3.  **Tênis de Corrida Relativística:** (Você corre na velocidade da luz, mas envelhece 10 anos a cada passo).
4.  **Torradeira do Amor:** (Torra o pão perfeito, mas faz você se apaixonar pela torradeira).
5.  **Luvas do Midas Reverso:** (Transforma ouro em chumbo, útil para economia, mas arruína joias).

Inclua descrições detalhadas e sugira um prompt de imagem para cada um (para uso futuro no gerador "Nano Banana").

---

## ETAPA 4: Geração de Dados para ML (O Cenário Brasileiro)

Esta é a parte crítica para a aula de Machine Learning.

**Ação:**
Crie o arquivo `backend/data_gen.py`.
Use a biblioteca `faker` com locale `pt_BR`.
Crie uma função `generate_historical_data(n_users=1000)` que:
1. Gere usuários espalhados pelos estados do Brasil (use lat/long reais aproximadas dos estados para plotagem futura).
2. Gere um histórico de compras (CSV) com timestamp, user_id, product_id, valor, e lat/long do usuário.
3. Adicione tendências: Usuários do Sul compram mais "Microscópios", usuários do Nordeste compram mais "Tênis" (para criar viés detectável em regressão).
4. Exporte isso para `data/sales_history.csv`.

---

## ETAPA 5: Endpoints de Simulação e Tráfego (Black Friday)

Precisamos estressar o Kubernetes.

**Ação:**
Crie o arquivo `backend/main.py`.
- Importe o setup de telemetria.
- Crie endpoint `GET /products`.
- Crie endpoint `POST /buy` (que aceita falhas randômicas baseadas em headers para teste de resiliência).
- Crie endpoint `POST /simulation/black-friday`:
    - Deve disparar uma task assíncrona (`asyncio`) que simula centenas de compras por segundo.
    - Deve aceitar parâmetros de `intensity` e `error_rate`.
    - Deve gerar spans de trace para cada "compra falsa" para visualizar o gargalo no Jaeger.
- Crie endpoint `GET /health` e `GET /metrics` (para Prometheus).

---

## ETAPA 6: Frontend (Next.js + Shadcn)

**Ação:**
Gere as instruções e arquivos para o Frontend na pasta `frontend/`.
1.  Crie um componente `ProductCard` elegante usando componentes estilo Shadcn (Card, Button, Badge).
    - O card deve mostrar o "Preço" (em Reais) e o "Preço da Maldição" (texto pequeno em vermelho).
2.  Crie a página principal que consome o `GET /products` do backend.
3.  Implemente um botão "Simular Black Friday" no rodapé que chama o endpoint de simulação.
4.  Use placeholders para as imagens, mas insira um comentário no código onde as imagens geradas pelo "Nano Banana" devem ficar.

---

## ETAPA 7: Kubernetes Manifests

Para a aula de K8s.

**Ação:**
Crie a pasta `k8s/`.
1.  `deployment.yaml`: Deployment do backend (réplicas: 3) e frontend.
2.  `service.yaml`: Services (ClusterIP para back, LoadBalancer/NodePort para front).
3.  `hpa.yaml`: HorizontalPodAutoscaler configurado para escalar o backend se CPU > 50% (para reagir à simulação de Black Friday).

---

## ETAPA EXTRA: Prompts de Imagem (Nano Banana)

**Ação:**
Crie um arquivo `assets/IMAGE_PROMPTS.txt`.
Liste os prompts otimizados para gerar imagens realistas dos 5 itens definidos na Etapa 3. O estilo deve ser "Fotorealismo cinematográfico, iluminação de estúdio, produto em pedestal, fundo escuro e misterioso".

---