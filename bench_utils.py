import json
import numpy as np

def remover_outliers(amostras):
    a = np.asarray(amostras, dtype=float)
    if a.size < 4:
        return a
    q1 = np.percentile(a, 25)
    q3 = np.percentile(a, 75)
    iqr = q3 - q1
    limite_inf = q1 - 1.5 * iqr
    limite_sup = q3 + 1.5 * iqr
    mascara = (a >= limite_inf) & (a <= limite_sup)
    return a[mascara]

def estatisticas(amostras):
    a = np.asarray(amostras, dtype=float)
    n = int(a.size)
    return {
        "n_amostras": n,
        "media": float(a.mean()) if n > 0 else 0.0,
        "variancia": float(a.var(ddof=1)) if n > 1 else 0.0,
        "desvio_padrao": float(a.std(ddof=1)) if n > 1 else 0.0,
        "min": float(a.min()) if n > 0 else 0.0,
        "max": float(a.max()) if n > 0 else 0.0,
    }

def resumir_tempos(tempos_brutos, n_aquecimento):
    apos_aquecimento = np.asarray(tempos_brutos, dtype=float)[n_aquecimento:]
    validos = remover_outliers(apos_aquecimento)
    return estatisticas(validos), validos

def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def carregar_json(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)
