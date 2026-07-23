"""Carregamento da configuração central (config/config.yaml).

Uso:
    from obesity.config import load_config
    cfg = load_config()
    cfg.seed                      # -> 42
    cfg["split"]["test_size"]     # acesso dict cru
    cfg.path("raw")               # -> Path absoluto pra data/raw/Obesity.csv
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

# raiz do repo = dois níveis acima deste arquivo (src/obesity/config.py)
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "config" / "config.yaml"


@dataclass(frozen=True)
class Config:
    """Wrapper fino e tipado sobre o dict do YAML."""

    raw: dict[str, Any]

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw.get(key, default)

    @property
    def seed(self) -> int:
        return int(self.raw["seed"])

    @property
    def target(self) -> str:
        return str(self.raw["target"])

    def path(self, key: str) -> Path:
        """Resolve uma entrada de `paths` pra caminho absoluto a partir da raiz."""
        rel = self.raw["paths"][key]
        p = Path(rel)
        return p if p.is_absolute() else (ROOT / p)


def load_config(path: str | Path = DEFAULT_CONFIG) -> Config:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    with open(p, encoding="utf-8") as f:
        return Config(raw=yaml.safe_load(f))
