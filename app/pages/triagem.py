"""Triagem de Risco — Track B (risco por estilo de vida, sem antropometria)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402
from app.lib.forms import render_form  # noqa: E402
from app.lib.predict import predict  # noqa: E402
from app.lib.schema import CLASS_PT  # noqa: E402


def _faixa(risco: float) -> tuple[str, str]:
    if risco >= 0.66:
        return "Alto", "risk-high"
    if risco >= 0.33:
        return "Moderado", "risk-mid"
    return "Baixo", "risk-low"


st.markdown('<div class="eyebrow">Predição · Track B</div>', unsafe_allow_html=True)
st.title("Triagem de risco por estilo de vida")
st.markdown(
    '<div class="disclaimer">Sem peso ou altura — estima risco de excesso de peso '
    "só por hábitos. É apoio à conversa preventiva, não diagnóstico. Acurácia "
    "menor que o Diagnóstico, por design.</div>",
    unsafe_allow_html=True,
)

values = render_form("B")

if st.button("Avaliar risco", type="primary", width="stretch"):
    r = predict("B", values)
    risco = r["risco"]
    rotulo, classe_css = _faixa(risco)
    st.divider()
    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=risco * 100,
                number={"suffix": "%", "font": {"family": "JetBrains Mono"}},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#2A7F8C"},
                    "steps": [
                        {"range": [0, 33], "color": "#E8F0F1"},
                        {"range": [33, 66], "color": "#FBF3E3"},
                        {"range": [66, 100], "color": "#F6E1D6"},
                    ],
                },
            )
        )
        fig.update_layout(height=280, margin=dict(l=20, r=20, t=30, b=0), font=dict(family="Inter"))
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.markdown('<div class="eyebrow">Risco de excesso de peso</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-badge {classe_css}">{rotulo}</div>', unsafe_allow_html=True
        )
        st.markdown(
            f"Probabilidade de estar acima do peso normal: **{risco:.0%}**.  \n"
            f"Perfil mais provável: **{CLASS_PT[r['classe']]}**."
        )
        st.caption(
            "Fatores mais influentes na base: idade, sexo, consumo de "
            "vegetais, histórico familiar e álcool."
        )
