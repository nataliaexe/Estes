# Estes

Plataforma aberta de investigação ambiental. O projeto reúne uma interface web e uma API para registrar investigações ambientais, consultar fontes científicas e organizar evidências, materiais, hipóteses e protocolos de forma rastreável.

> O Estes é um protótipo em desenvolvimento. Não substitui análise laboratorial, avaliação profissional ou políticas públicas. Hipóteses e resultados precisam de validação independente.

## Estado atual

O repositório contém:

- **Frontend:** Next.js 16 e React 19, com páginas para abrir e acompanhar investigações (casos, evidências, materiais, hipóteses e protocolos), Modo Simulação, Quantum Cell, sobre, entrada e perfil.
- **API:** FastAPI com rotas para casos, evidências, materiais, hipóteses, protocolos, linhagem de dados, busca científica, autenticação e verificação de saúde. O diretório `backend/app/routers/` ainda contém routers de um protótipo anterior (clima, queimadas, notícias, IA etc.) que não estão montados na aplicação.
- **Busca científica:** integrações implementadas para Semantic Scholar, Crossref e OpenAlex, com persistência/cache em PostgreSQL e busca opcional na web via Tavily.
- **Extração de evidências:** fluxo que usa abstracts disponíveis e pede trechos literais, limitações e classificação à IA. Um validador estrito rejeita trechos sem correspondência literal, números ausentes do trecho e confiança fora da faixa; a validação não comprova que a afirmação decorre semanticamente da fonte, então a revisão humana continua obrigatória.
- **Modo Simulação:** cenários locais e determinísticos com conteúdo explicitamente sintético. Não consulta APIs e não deve ser interpretado como medição ambiental nem como referência científica.
- **Infraestrutura local:** PostgreSQL com pgvector e Redis via Docker Compose; migrações Alembic.
- **Testes automatizados:** testes assíncronos da API, da validação de entradas e da autenticação, dos parsers científicos, da extração de evidências e do comportamento dos probes. A CI também cria o banco do zero pelas migrações e confere se ele corresponde aos modelos.

### Limites que devem aparecer em uma demonstração

- Os testes automatizados cobrem regras e respostas simuladas. A rota `/api/v1/health/apis` verifica dependências e APIs reais configuradas, mas disponibilidade externa pode variar.
- Não há evidência no código de validação experimental do Quantum Cell. Trate-o como hipótese de pesquisa.
- Integrações externas precisam de rede, credenciais quando aplicável e serviços locais configurados. A presença de uma integração no código não garante disponibilidade ou validação operacional.
- Semantic Scholar pode limitar tráfego com HTTP 429. Crossref e OpenAlex funcionaram no último smoke test real; Groq, Gemini, Ollama e Open-Meteo também foram verificados. Esses resultados são pontuais.
- Não há no fluxo atual um registro reprodutível completo que conecte toda evidência, hipótese, recursos, testes e resultados como descrito no pitch.
- O README e a interface não devem apresentar impactos ambientais, números de cobertura ou alegações jurídicas sem fonte primária verificável e contexto.

## Estrutura

```text
backend/
  app/                 API, modelos, esquemas, serviços e rotas
  alembic/             migrações do banco
  scripts/             seeds e verificações manuais
  docker-compose.yml   PostgreSQL/pgvector e Redis
  requirements.txt
frontend/
  app/                 páginas e componentes Next.js
```

## Desenvolvimento local

### 1. Configurar variáveis

Copie `backend/.env.example` para `backend/.env`. Crie `frontend/.env.local` com `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`. Configure as chaves dos provedores que pretende usar. Não compartilhe arquivos `.env`.

A API não inicia com a `SECRET_KEY` de exemplo nem com chaves de menos de 32 caracteres. Gere uma chave aleatória e coloque-a em `backend/.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 2. Iniciar dependências e API

```bash
cd backend
docker compose up -d
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

A API e sua documentação ficam, por padrão, em `http://localhost:8000` e `http://localhost:8000/docs`.

### 3. Iniciar frontend

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

O frontend usa `NEXT_PUBLIC_API_URL` para localizar a API. Defina essa variável em `frontend/.env.local` quando necessário.

## Verificações

```bash
# Backend
cd backend
pytest -q
ruff check app tests

# Migrações (com o Docker Compose ativo): o banco criado do zero
# precisa corresponder aos modelos
alembic upgrade head
alembic check

# Frontend
cd frontend
npm run typecheck
npm run lint
npm run build
```

O build de produção usa Webpack. O ESLint usa as regras recomendadas pelo Next.js; execute novamente as verificações após alterações.

## Pitch e Quantum Cell

O pitch deve separar claramente funcionalidades presentes, integrações configuráveis, comportamentos planejados e resultados ainda não medidos. O Quantum Cell é apresentado como linha de pesquisa em sensoriamento óptico com derivados de celulose de eucalipto; não há validação experimental concluída neste repositório.

## Licença

Este projeto é distribuído sob a licença MIT. Consulte o arquivo [LICENSE](./LICENSE) para os termos completos.
