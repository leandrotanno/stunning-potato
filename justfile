# obesity-tc4 — atalhos (uv por baixo). `just` sozinho lista tudo.
set shell := ["bash", "-uc"]

default:
    @just --list

# instala todas as deps (train + app + dev)
setup:
    uv sync

# só o runtime de produção + app (o que vai pro container)
setup-app:
    uv sync --no-default-groups --group app

# abre o JupyterLab pros notebooks de EDA/modelagem
lab:
    uv run jupyter lab notebooks/

# limpa dados + deriva features (Fase 1 e 2)
data:
    uv run python -m obesity.data
    uv run python -m obesity.features

# treina os dois modelos (Track A + Track B)
train:
    uv run python -m obesity.train

# avaliação + figuras (Fase 4)
evaluate:
    uv run python -m obesity.evaluate

# explicabilidade SHAP do Track B (Fase 4)
explain:
    uv run python -m obesity.explain

# roda o app Streamlit (funciona local e no Codespaces)
app:
    uv run streamlit run app/streamlit_app.py --server.address 0.0.0.0 --server.headless true

# testes + lint
test:
    uv run pytest
    uv run ruff check src tests

# formata e autofix
fmt:
    uv run ruff format src tests app
    uv run ruff check --fix src tests app

# build da imagem docker pro deploy (VPS / Traefik / Dokploy)
docker-build:
    docker build -f deploy/Dockerfile -t obesity-tc4 .
