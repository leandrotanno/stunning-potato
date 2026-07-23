"""Renderização compartilhada do formulário a partir do schema (usada nas 2 páginas)."""

from __future__ import annotations

import streamlit as st
from app.lib.schema import FIELDS


def render_form(track: str) -> dict:
    """Desenha os campos aplicáveis ao track e devolve os valores crus do modelo."""
    campos = {k: v for k, v in FIELDS.items() if v.get("track") in (None, track.upper())}
    values: dict = {}
    cols = st.columns(2)
    for i, (nome, spec) in enumerate(campos.items()):
        col = cols[i % 2]
        with col:
            if spec["type"] == "select":
                escolha = st.selectbox(spec["label"], list(spec["options"]), key=nome)
                values[nome] = spec["options"][escolha]
            elif spec["type"] == "number":
                values[nome] = st.number_input(
                    spec["label"],
                    min_value=float(spec["min"]),
                    max_value=float(spec["max"]),
                    value=float(spec["default"]),
                    step=float(spec["step"]),
                    key=nome,
                )
                if float(spec["step"]).is_integer():
                    values[nome] = int(values[nome])
            elif spec["type"] == "scale":
                labels = spec["labels"]
                escolha = st.select_slider(
                    spec["label"],
                    options=list(labels),
                    value=list(labels)[len(labels) // 2],
                    format_func=lambda v, L=labels: L[v],
                    key=nome,
                )
                values[nome] = int(escolha)
    return values
