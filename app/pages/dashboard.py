"""Dashboard analítico — visão de negócio para a equipe médica."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import json  # noqa: E402

import streamlit as st  # noqa: E402
from app.lib.paths import FIGURES, MODELS  # noqa: E402

meta = json.loads((MODELS / "metadata.json").read_text(encoding="utf-8"))


def fig(name: str):
    p = FIGURES / name
    if p.exists():
        st.image(str(p), width="stretch")
    else:
        st.info(f"Figura ausente: {name} — rode `just evaluate` e `just explain`.")


st.markdown('<div class="eyebrow">Análise · estudo sobre obesidade</div>', unsafe_allow_html=True)
st.title("Dashboard analítico")

m = st.columns(4)
m[0].metric("Acurácia · Diagnóstico", f"{meta['tracks']['A']['test']['accuracy']:.1%}")
m[1].metric("Acurácia · Triagem", f"{meta['tracks']['B']['test']['accuracy']:.1%}")
m[2].metric("Registros", "2.087")
m[3].metric("Sintético (SMOTE)", "~77%")

st.divider()
st.subheader("1. A base tem duas verdades")
st.markdown(
    "Antes de qualquer modelo, dois fatos mudam a leitura de tudo: **77% dos dados "
    "são sintéticos** (SMOTE) e o **rótulo é o IMC bucketizado**. Ignorar isso leva "
    "a conclusões clínicas infladas."
)
c1, c2 = st.columns(2)
with c1:
    fig("02_sintetico_fingerprint.png")
    st.caption("Assinatura sintética: valores não-inteiros em escalas que deveriam ser discretas.")
with c2:
    fig("05_prova_smote.png")
    st.caption(
        "O subset real é desbalanceado; o SMOTE o tornou artificialmente "
        "uniforme. ~96% da obesidade grave é sintética."
    )

st.divider()
st.subheader("2. O desempenho fácil é só o IMC")
c3, c4 = st.columns([1.1, 1])
with c3:
    fig("08_ablacao_imc.png")
with c4:
    st.markdown(
        "Remover a antropometria derruba a acurácia de **99%** para **80%**. "
        "Por isso separamos os modelos: o Diagnóstico confirma o que a balança já "
        "diz; a Triagem enfrenta o problema real — prever risco sem medir."
    )
    fig("01_bmi_por_classe.png")

st.divider()
st.subheader("3. O que empurra o risco (Triagem)")
c5, c6 = st.columns([1, 1])
with c5:
    fig("09_shap_importance_b.png")
with c6:
    st.markdown(
        "Entre os fatores **acionáveis**, destacam-se consumo de vegetais, "
        "atividade física, álcool e o hábito de beliscar. Idade e sexo lideram, "
        "mas não são alvo de intervenção — e podem refletir a estrutura do dado "
        "sintético. A conversa preventiva deve focar no que dá para mudar."
    )

st.divider()
st.subheader("4. Onde o modelo acerta e erra")
fig("06_matrizes_confusao.png")
st.markdown(
    "O Diagnóstico é quase perfeito. Na Triagem, o **Peso normal** é a classe mais "
    "confundida (F1 ~0,56) — o meio-termo comportamental é ambíguo — enquanto a "
    "**Obesidade III** é 'fácil' (F1 ~0,99), lembrando que é quase toda sintética."
)
