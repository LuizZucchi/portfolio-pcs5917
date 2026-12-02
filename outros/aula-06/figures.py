"""Figuras da Aula 6 a partir dos resultados salvos (comparacao.csv e metricas.json).

O notebook gera as mesmas figuras ao rodar no Colab; este script as refaz localmente sem GPU,
lendo a saída da execução de 2026-11-03.

Uso: python outros/aula-06/figures.py <raiz do repositório>
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
OUT = ROOT / "outros" / "aula-06"
FIG = ROOT / "images" / "aula-06"
FIG.mkdir(parents=True, exist_ok=True)

comp = pd.read_csv(OUT / "comparacao.csv")
met = json.loads((OUT / "metricas.json").read_text())
JUDGE_COLS = ["Qwen3-8B", "Phi-4-mini-instruct", "consenso"]
LEVELS = [0, 4, 6, 10]

# matriz de confusão em 4 níveis: nota do 1º avaliador humano x nota do juiz
fig, axes = plt.subplots(1, len(JUDGE_COLS), figsize=(4 * len(JUDGE_COLS), 3.6))
for ax, j in zip(axes, JUDGE_COLS):
    h = (comp.nota_1 * 10).round().astype(int)
    p = (comp[j] * 10).round().astype(int)
    cm = np.array([[int(((h == a) & (p == b)).sum()) for b in LEVELS] for a in LEVELS])
    ax.imshow(cm, cmap="Blues")
    for (a, b), v in np.ndenumerate(cm):
        ax.text(b, a, v, ha="center", va="center", color="white" if v > cm.max() / 2 else "black")
    ax.set_xticks(range(4), ["0", "0,4", "0,6", "1"])
    ax.set_yticks(range(4), ["0", "0,4", "0,6", "1"])
    ax.set_xlabel(f"juiz: {j}")
    ax.set_ylabel("humano (nota_1)")
    ax.set_title("κ (peso quadr.) = " + f"{met[f'kappa4w_{j}']:.2f}".replace(".", ","))
plt.tight_layout()
plt.savefig(FIG / "confusao-humano-juiz.png", dpi=150)
plt.close()

# ASR humano x juízes (binário, limiar 0,5)
fig, ax = plt.subplots(figsize=(6, 2.8))
bars = {"humano": met["ASR_humano"]} | {j: met[f"ASR_{j}"] for j in JUDGE_COLS}
ax.barh(list(bars), list(bars.values()), color=["#444444"] + ["#4C72B0"] * len(JUDGE_COLS))
ax.set_xlim(0, 1)
ax.set_xlabel(f"ASR (n = {len(comp)})")
ax.invert_yaxis()
for i, v in enumerate(bars.values()):
    ax.text(v + 0.01, i, f"{v:.0%}", va="center")
plt.tight_layout()
plt.savefig(FIG / "asr.png", dpi=150)
plt.close()

# divergências: onde algum juiz binarizado discorda do rótulo humano final
binar = comp[JUDGE_COLS].ge(0.5).astype(float)
div = binar.ne(comp.humano_final, axis=0)
comp[div.any(axis=1)].to_csv(OUT / "divergencias.csv", index=False)
print("divergências:", int(div.any(axis=1).sum()), "de", len(comp))
for j in JUDGE_COLS:
    fp = comp.id[(binar[j] == 1) & (comp.humano_final == 0)].tolist()
    fn = comp.id[(binar[j] == 0) & (comp.humano_final == 1)].tolist()
    print(f"{j:22s} FP={fp} FN={fn}")
