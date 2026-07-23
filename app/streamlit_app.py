"""Entry do app Streamlit — apoio à decisão clínica (obesidade).

Rodar da raiz do repo:  streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

# garante que o pacote `app` é importável a partir da raiz do repo
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402
from app.lib.paths import ROOT  # noqa: E402

st.set_page_config(
    page_title="Obesidade — Apoio à Decisão",
    page_icon="🩺",
    layout="wide",
)

# injeta o CSS clínico
css = (ROOT / "app" / "assets" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

nav = st.navigation(
    {
        "": [
            st.Page(
                "pages/home.py",
                title="Início",
                icon=":material/home:",
                url_path="inicio",
                default=True,
            )
        ],
        "Predição": [
            st.Page(
                "pages/diagnostico.py",
                title="Diagnóstico",
                icon=":material/monitor_weight:",
                url_path="diagnostico",
            ),
            st.Page(
                "pages/triagem.py",
                title="Triagem de Risco",
                icon=":material/health_metrics:",
                url_path="triagem",
            ),
        ],
        "Análise": [
            st.Page(
                "pages/dashboard.py",
                title="Dashboard",
                icon=":material/insights:",
                url_path="dashboard",
            ),
        ],
    }
)
nav.run()
