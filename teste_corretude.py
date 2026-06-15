import numpy as np
from filtros import FILTROS
from particao import calcular_particao


def paralelo_simulado(img, kernel, n_processos):
    altura, largura = img.shape
    linhas_por_processo, counts, deslocamentos = calcular_particao(altura, n_processos, largura)

    blocos_saida = []
    for r in range(n_processos):
        start_row = sum(linhas_por_processo[:r])
        end_row   = start_row + linhas_por_processo[r]
        halo_top = max(0, start_row - 1)
        halo_bot = min(altura, end_row + 1)
        sub = img[halo_top:halo_bot]
        filtered_sub = kernel(sub)
        offset = start_row - halo_top  
        blocos_saida.append(filtered_sub[offset : offset + linhas_por_processo[r]])

    return np.vstack(blocos_saida)

def main():
    rng = np.random.default_rng(0)
    falhas = 0
    for (altura, largura) in [(10, 7), (101, 33), (256, 100), (333, 64)]:
        img = rng.integers(0, 256, size=(altura, largura), dtype=np.uint8)
        for nome, kernel in FILTROS.items():
            esperado = kernel(img)  # referencia sequencial
            for n_processos in [1, 2, 3, 4, 8]:
                if n_processos > altura:
                    continue
                obtido = paralelo_simulado(img, kernel, n_processos)
                if np.array_equal(obtido, esperado):
                    status = "OK  "
                else:
                    status = "FALHA"
                    falhas += 1
                print(f"{status} filtro={nome:8s} img={altura}x{largura} P={n_processos}")

    print()
    if falhas == 0:
        print(">>> TODOS OS TESTES PASSARAM: paralelo == sequencial (incluindo bordas e divisao desigual).")
    else:
        print(f">>> {falhas} TESTE(S) FALHARAM.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
