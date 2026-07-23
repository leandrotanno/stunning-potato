"""Página inicial — apresentação de negócio dos dois modelos."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import json  # noqa: E402

import streamlit as st  # noqa: E402
from app.lib.paths import MODELS  # noqa: E402

meta = json.loads((MODELS / "metadata.json").read_text(encoding="utf-8"))
acc_a = meta["tracks"]["A"]["test"]["accuracy"]
acc_b = meta["tracks"]["B"]["test"]["accuracy"]

st.markdown('<div class="eyebrow">Apoio à decisão clínica</div>', unsafe_allow_html=True)
st.title("Avaliação de obesidade em dois olhares")
st.markdown(
    "Dois modelos com papéis distintos: um **confirma** a categoria de peso quando "
    "há medição, o outro **estima risco** a partir do estilo de vida — para triagem "
    "e conversa preventiva, antes de qualquer balança."
)

st.markdown(
    '<div class="disclaimer">⚕️ Ferramenta de <b>apoio à decisão</b>, não um '
    "dispositivo médico. Nenhuma conduta deve se basear apenas nestes modelos.</div>",
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)
with c1:
    st.markdown(
        f'<div class="card"><div class="eyebrow">Diagnóstico · Track A</div>'
        f'<h3 style="margin:.3rem 0">Confirmação de status</h3>'
        f"<p>Usa peso e altura. Padroniza a rotulagem da categoria de peso. "
        f"É, por construção, uma calculadora de IMC assistida.</p>"
        f'<span class="mono" style="font-size:1.5rem;color:#2A7F8C">{acc_a:.1%}</span>'
        f'<span style="color:#6b7a80"> acurácia (teste)</span></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="card"><div class="eyebrow">Triagem · Track B</div>'
        f'<h3 style="margin:.3rem 0">Risco por estilo de vida</h3>'
        f"<p>Sem peso nem altura. Estima risco de obesidade a partir de hábitos "
        f"— o modelo clinicamente acionável para prevenção.</p>"
        f'<span class="mono" style="font-size:1.5rem;color:#E8A33D">{acc_b:.1%}</span>'
        f'<span style="color:#6b7a80"> acurácia (teste)</span></div>',
        unsafe_allow_html=True,
    )

st.markdown("")
st.markdown(
    "**Uma ressalva honesta:** a base é ~77% sintética (SMOTE). O balanceamento "
    "não reflete prevalência real e as classes de obesidade grave são quase "
    "inteiramente artificiais. Detalhes no **Dashboard**."
)
