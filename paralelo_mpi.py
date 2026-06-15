import argparse
import numpy as np
import cv2
from mpi4py import MPI

from filtros import FILTROS
from bench_utils import resumir_tempos, salvar_json
from particao import calcular_particao


def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()   
    size = comm.Get_size()   

    p = argparse.ArgumentParser(description="Versao paralela (MPI) dos filtros.")
    p.add_argument("--filtro", choices=list(FILTROS.keys()), required=True)
    p.add_argument("--reps", type=int, default=30,
                   help="repeticoes medidas dentro do loop (pagina 16 dos slides)")
    p.add_argument("--aquecimento", type=int, default=2,
                   help="repeticoes de warm-up descartadas (pagina 16 dos slides)")
    p.add_argument("--imagem", type=str, default="imagem.png")
    p.add_argument("--saida", type=str, default=None)
    args = p.parse_args()

    kernel = FILTROS[args.filtro]
    if rank == 0:
        img = cv2.imread(args.imagem, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise FileNotFoundError(
                f"Imagem '{args.imagem}' nao encontrada ou formato nao suportado.")
        img = np.ascontiguousarray(img, dtype=np.uint8)
        altura, largura = img.shape
    else:
        img = None
        altura = largura = None

    altura = comm.bcast(altura, root=0)
    largura = comm.bcast(largura, root=0)

    if size > altura:
        if rank == 0:
            print("ERRO: ha mais processos do que linhas na imagem.")
        return
    if rank != 0:
        img = np.empty((altura, largura), dtype=np.uint8)  # buffer de recepcao

    comm.Bcast(img, root=0)  

    linhas_por_processo, counts, deslocamentos = calcular_particao(altura, size, largura)
    start_row = sum(linhas_por_processo[:rank])           # primeira linha minha
    end_row   = start_row + linhas_por_processo[rank]     # limite superior (excl.)

    local_saida = None
    tempos = []

    for _ in range(args.aquecimento + args.reps):
        comm.Barrier()  
        t0 = MPI.Wtime()
        halo_top = max(0, start_row - 1)
        halo_bot = min(altura, end_row + 1)
        sub = img[halo_top:halo_bot]  

        filtered_sub = kernel(sub)
        offset = start_row - halo_top
        local_saida = np.ascontiguousarray(
            filtered_sub[offset : offset + linhas_por_processo[rank]]
        )

        comm.Barrier()  
        t1 = MPI.Wtime()
        dt = comm.reduce(t1 - t0, op=MPI.MAX, root=0)
        if rank == 0:
            tempos.append(dt)

    if rank == 0:
        imagem_filtrada = np.empty(altura * largura, dtype=np.uint8)
    else:
        imagem_filtrada = None

    destino = [imagem_filtrada, counts, deslocamentos, MPI.UNSIGNED_CHAR]
    comm.Gatherv(local_saida.ravel(), destino, root=0)

    if rank == 0:
        imagem_filtrada = imagem_filtrada.reshape(altura, largura)
        estat, validos = resumir_tempos(tempos, args.aquecimento)

        resultado = {
            "modo": "paralelo",
            "filtro": args.filtro,
            "n_processos": size,
            "imagem": {"altura": int(altura), "largura": int(largura)},
            "linhas_por_processo": linhas_por_processo,
            "tempos_brutos": tempos,
            "tempos_validos": validos.tolist(),
            "estatisticas": estat,
        }

        caminho = args.saida or f"par_{args.filtro}_{size}.json"
        salvar_json(caminho, resultado)

        saida_png = f"saida_{args.filtro}_{size}p.png"
        cv2.imwrite(saida_png, imagem_filtrada)

        print(f"[PAR {args.filtro} n={size}] media = {estat['media']:.4f}s  "
              f"variancia = {estat['variancia']:.2e}  "
              f"(amostras={estat['n_amostras']})  -> {caminho}")


if __name__ == "__main__":
    main()
