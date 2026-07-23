# obesity-tc4 — Predição de Nível de Obesidade

POSTECH FIAP — Tech Challenge Fase 4 (Data Analytics).

Modelo de ML pra auxiliar a equipe médica a avaliar obesidade a partir da base
`Obesity.csv` (UCI — *Estimation of Obesity Levels Based On Eating Habits and
Physical Condition*).

## Duas verdades sobre a base (e por que dois modelos)

1. **O rótulo é o IMC bucketizado.** As faixas de IMC por classe batem com as
   categorias da OMS. Um modelo com `Weight` + `Height` acerta ~96% porque está
   recalculando a fórmula que gerou o alvo — não "prevendo" nada de útil pra um
   médico que já tem uma balança.
2. **~77% das linhas são sintéticas** (geradas via SMOTE no Weka, conforme o
   paper original). As classes estão artificialmente balanceadas; isso não
   reflete prevalência real e todo insight clínico carrega esse asterisco.

Por isso o projeto entrega **dois modelos**:

- **Track A — Diagnóstico** (7 classes, todas as features). Cumpre o requisito
  de >75% de assertividade; é transparente que o mérito vem da antropometria.
- **Track B — Risco comportamental** (SEM peso/altura/IMC). Estima risco de
  obesidade só por estilo de vida — o modelo clinicamente relevante, pra
  triagem/prevenção. O gap de acurácia em relação ao Track A é, ele próprio,
  um dos insights do estudo.

## Stack

- **mise** — runtime (Python 3.12 + uv)
- **uv** — deps com dependency groups (`train` / `app` / `dev`)
- **just** — atalhos de tarefa
- **scikit-learn / XGBoost / Optuna / SHAP** — pipeline e explicabilidade
- **Streamlit + Plotly** — app preditivo + dashboard
- **Docker + Traefik/Dokploy** — deploy (subdomínio em `tanno.online`)

## Deploy — Streamlit Community Cloud

O app é servido gratuitamente pelo Streamlit Community Cloud, com URL permanente.

1. Faça o push do repositório para o GitHub (público).
2. Acesse [share.streamlit.io](https://share.streamlit.io) e entre com o GitHub.
3. **New app → From existing repo** e preencha:
   - **Repository:** `<seu-usuario>/obesity-tc4`
   - **Branch:** `main`
   - **Main file path:** `app/streamlit_app.py`
4. **Deploy**. O build lê o `requirements.txt` e leva ~2–3 min.

Não é preciso treinar nada no deploy: os modelos (`models/*.pkl`) e as figuras
(`reports/figures/*.png`) estão versionados no repositório.

**Sobre o `requirements.txt`:** o Streamlit Cloud não usa `uv`. Ele contém apenas
as dependências de *runtime*, com `scikit-learn` e `xgboost` pinados nas versões
que treinaram os modelos (ver `models/metadata.json`) para evitar erro de
unpickle, e usando `xgboost-cpu` para não baixar as bibliotecas CUDA. O ambiente
de desenvolvimento continua sendo gerido por `uv` (`pyproject.toml` + `uv.lock`).

## Como rodar

### Opção 1 — GitHub Codespaces (recomendado para o time, zero instalação)

No GitHub: **Code → Codespaces → Create codespace on main**.

O `.devcontainer` faz tudo sozinho: sobe Python 3.12, instala `uv` e `just`, e
roda `uv sync`. Quando o terminal abrir, o ambiente já está pronto. Aí basta:

```bash
just app
```

A porta 8501 é encaminhada automaticamente — o VS Code abre um preview, ou clique
na aba **Ports** para abrir no navegador. Modelos e figuras já vêm versionados,
então o app e o dashboard funcionam de imediato, **sem treinar nada**.

Comandos opcionais (nada disso é necessário para só ver o app):

```bash
just            # lista todas as tarefas disponíveis
just test       # roda os testes + lint
just train      # retreina os dois modelos (~2 min)
just evaluate   # regenera métricas e figuras
just explain    # regenera o SHAP do Track B
```

### Opção 2 — Local com mise (a stack completa)

```bash
mise install          # instala Python 3.12 + uv pinados
just setup            # uv sync (train + app + dev)
just app              # http://localhost:8501
```

### Opção 3 — Local só com uv (sem mise, sem just)

```bash
uv sync
uv run streamlit run app/streamlit_app.py
```

Para regenerar tudo do zero (dados → modelos → figuras):

```bash
uv run python -m obesity.data
uv run python -m obesity.train
uv run python -m obesity.evaluate
uv run python -m obesity.explain
```

## Como rodar (referência rápida — tarefas `just`)

## Estrutura

```
config/     config.yaml (seeds, paths, feature sets A/B)
data/       raw / interim / processed
src/obesity/  data, features, preprocessing, train, evaluate, explain
models/     .pkl treinados + metadata.json
reports/    figuras, métricas, model_card.md
app/        streamlit_app.py + pages/ (Diagnóstico, Triagem, Dashboard)
tests/      pytest
deploy/     Dockerfile + compose.yaml
docs/       entrega_links.txt + roteiro_video.md
```
