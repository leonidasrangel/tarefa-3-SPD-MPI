import argparse
import time
import numpy as np
import cv2

from filtros import FILTROS
from bench_utils import resumir_tempos, salvar_json

def main():
    p = argparse.ArgumentParser(description="Versao sequencial dos filtros.")
    p.add_argument("--filtro", choices=list(FILTROS.keys()), required=True)
    p.add_argument("--reps", type=int, default=30,
                   help="repeticoes medidas alem do aquecimento (pagina 16 dos slides)")
    p.add_argument("--aquecimento", type=int, default=2,
                   help="warm-up: repeticoes descartadas no inicio")
    p.add_argument("--imagem", type=str, default="imagem.png")
    p.add_argument("--saida", type=str, default=None)
    args = p.parse_args()

    kernel = FILTROS[args.filtro]
    img = cv2.imread(args.imagem, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(
            f"Imagem '{args.imagem}' nao encontrada ou formato nao suportado.")
    img = np.ascontiguousarray(img, dtype=np.uint8)

    tempos = []
    saida = None
    for _ in range(args.aquecimento + args.reps):
        t0 = time.perf_counter()
        saida = kernel(img)
        t1 = time.perf_counter()
        tempos.append(t1 - t0)

    estat, validos = resumir_tempos(tempos, args.aquecimento)

    resultado = {
        "modo": "sequencial",
        "filtro": args.filtro,
        "n_processos": 1,
        "imagem": {"altura": int(img.shape[0]), "largura": int(img.shape[1])},
        "tempos_brutos": tempos,
        "tempos_validos": validos.tolist(),
        "estatisticas": estat,
    }

    caminho = args.saida or f"seq_{args.filtro}.json"
    salvar_json(caminho, resultado)
    saida_png = f"saida_{args.filtro}_seq.png"
    cv2.imwrite(saida_png, saida)

    print(f"[SEQ {args.filtro}] media = {estat['media']:.4f}s  "
          f"variancia = {estat['variancia']:.2e}  "
          f"(n={estat['n_amostras']})  -> {caminho}")


if __name__ == "__main__":
    main()
