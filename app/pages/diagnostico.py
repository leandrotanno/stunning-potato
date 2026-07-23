"""Diagnóstico — Track A (confirmação de status com antropometria)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402
from app.lib.forms import render_form  # noqa: E402
from app.lib.predict import predict  # noqa: E402
from app.lib.schema import CLASS_ORDER, CLASS_PT  # noqa: E402

st.markdown('<div class="eyebrow">Predição · Track A</div>', unsafe_allow_html=True)
st.title("Diagnóstico — confirmação de status")
st.markdown(
    '<div class="disclaimer">Este modelo usa peso e altura: ele essencialmente '
    "confirma a categoria de IMC. Serve para padronizar a rotulagem, não para "
    "descoberta. Para avaliar risco <b>sem</b> medição, use a Triagem.</div>",
    unsafe_allow_html=True,
)

values = render_form("A")

if st.button("Avaliar", type="primary", width="stretch"):
    r = predict("A", values)
    st.divider()
    c1, c2 = st.columns([1, 1.4])
    with c1:
        st.markdown('<div class="eyebrow">Resultado</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-badge">{CLASS_PT[r["classe"]]}</div>', unsafe_allow_html=True
        )
        st.metric("IMC calculado", f"{r['bmi']:.1f}")
        st.metric("Confiança", f"{r['probs'][r['classe']]:.0%}")
    with c2:
        probs = [r["probs"][c] for c in CLASS_ORDER]
        fig = go.Figure(
            go.Bar(
                x=probs,
                y=[CLASS_PT[c] for c in CLASS_ORDER],
                orientation="h",
                marker_color=["#2A7F8C" if c == r["classe"] else "#CDD9DC" for c in CLASS_ORDER],
            )
        )
        fig.update_layout(
            height=320,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(tickformat=".0%", range=[0, 1]),
            yaxis=dict(autorange="reversed"),
            plot_bgcolor="white",
            font=dict(family="Inter"),
        )
        st.plotly_chart(fig, width="stretch")
