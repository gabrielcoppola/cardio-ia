## Métricas no conjunto de teste

| Modelo | Limiar | Acurácia | Precisão | Recall (sensib.) | Especificidade | F1-score | AUC-ROC |
|---|---|---|---|---|---|---|---|
| CNN simples (do zero) | 0.388 | 0.786 | 0.740 | 0.883 | 0.689 | 0.805 | 0.865 |
| Transfer Learning (resnet50) | 0.480 | 0.773 | 0.759 | 0.801 | 0.746 | 0.779 | 0.856 |

## Efeito do limiar (CNN simples (do zero))

| limiar | acurácia | sensibilidade | especificidade | cardiomegalias perdidas (FN) | alarmes falsos (FP) |
|---|---|---|---|---|---|
| 0.700 | 0.749 | 0.627 | 0.871 | 217 | 75 |
| 0.500 | 0.778 | 0.801 | 0.756 | 116 | 142 |
| 0.400 | 0.786 | 0.875 | 0.698 | 73 | 176 |
| 0.388 | 0.786 | 0.883 | 0.689 | 68 | 181 |
| 0.300 | 0.767 | 0.933 | 0.601 | 39 | 232 |
| 0.200 | 0.741 | 0.966 | 0.517 | 20 | 281 |
