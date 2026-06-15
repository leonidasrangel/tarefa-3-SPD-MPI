import argparse
import os
import subprocess
import sys

import numpy as np
from bench_utils import carregar_json

def executar(comando):
    print(">>", " ".join(comando))
    res = subprocess.run(comando)
    if res.returncode != 0:
        raise SystemExit(f"Comando falhou (codigo {res.returncode}): {' '.join(comando)}")

def main():
    p = argparse.ArgumentParser(description="Orquestra o benchmark sequencial vs MPI.")
    p.add_argument("--imagem", type=str, default="imagem.png")
    p.add_argument("--filtros", type=str, default="media,mediana")
    p.add_argument("--processos", type=str, default="2,4,8")
    p.add_argument("--reps", type=int, default=30,
                   help="iteracoes dentro do loop (pagina 16 dos slides: 30 iteracoes)")
    p.add_argument("--aquecimento", type=int, default=2)
    args = p.parse_args()

    filtros = [f.strip() for f in args.filtros.split(",") if f.strip()]
    lista_processos = [int(x) for x in args.processos.split(",") if x.strip()]

    python = sys.executable  

    mpiexec = "mpiexec"
    mpi_fixo = r"C:\Program Files\Microsoft MPI\Bin\mpiexec.exe"
    if not any(
        os.path.exists(os.path.join(d, "mpiexec.exe"))
        for d in os.environ.get("PATH", "").split(os.pathsep)
    ) and os.path.exists(mpi_fixo):
        mpiexec = mpi_fixo

    if not os.path.exists(args.imagem):
        print("Imagem nao encontrada; gerando uma nova...")
        executar([python, "gerar_imagem.py", "--saida", args.imagem])

    resultados = {} 

    for filtro in filtros:
        saida_seq = f"seq_{filtro}.json"
        executar([python, "sequencial.py",
                  "--filtro", filtro, "--reps", str(args.reps),
                  "--aquecimento", str(args.aquecimento),
                  "--imagem", args.imagem, "--saida", saida_seq])
        resultados[(filtro, 1)] = carregar_json(saida_seq)

        for nproc in lista_processos:
            saida_par = f"par_{filtro}_{nproc}.json"
            executar([mpiexec, "-n", str(nproc), python, "paralelo_mpi.py",
                      "--filtro", filtro, "--reps", str(args.reps),
                      "--aquecimento", str(args.aquecimento),
                      "--imagem", args.imagem, "--saida", saida_par])
            resultados[(filtro, nproc)] = carregar_json(saida_par)

    montar_tabela(filtros, lista_processos, resultados)
    desenhar_grafico(filtros, lista_processos, resultados)


def montar_tabela(filtros, lista_processos, resultados):
    linhas_csv = ["filtro,n_processos,tempo_medio_s,variancia,speedup,eficiencia"]
    linhas_md = ["| Filtro | Processos | Tempo medio (s) | Variancia | Speedup | Eficiencia |",
                 "|--------|-----------|-----------------|-----------|---------|------------|"]

    print("\n================ TABELA DE SPEEDUP ================")
    for filtro in filtros:
        t_seq = resultados[(filtro, 1)]["estatisticas"]["media"]
        var_seq = resultados[(filtro, 1)]["estatisticas"]["variancia"]
        print(f"{filtro:8s} | seq | {t_seq:8.4f}s | speedup 1.00")
        linhas_csv.append(f"{filtro},1,{t_seq:.6f},{var_seq:.3e},1.000,1.000")
        linhas_md.append(f"| {filtro} | 1 (seq) | {t_seq:.4f} | {var_seq:.2e} | 1.00 | 1.00 |")

        for nproc in lista_processos:
            estat = resultados[(filtro, nproc)]["estatisticas"]
            t_par = estat["media"]
            var = estat["variancia"]
            speedup = t_seq / t_par if t_par > 0 else float("nan")
            eficiencia = speedup / nproc
            print(f"{filtro:8s} | {nproc:2d}p | {t_par:8.4f}s | "
                  f"speedup {speedup:4.2f} | eficiencia {eficiencia:4.2f}")
            linhas_csv.append(f"{filtro},{nproc},{t_par:.6f},{var:.3e},{speedup:.3f},{eficiencia:.3f}")
            linhas_md.append(f"| {filtro} | {nproc} | {t_par:.4f} | {var:.2e} | {speedup:.2f} | {eficiencia:.2f} |")

    with open("resultados_speedup.csv", "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_csv) + "\n")
    with open("tabela_speedup.md", "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_md) + "\n")

    print("\nTabela salva em resultados_speedup.csv e tabela_speedup.md")


def desenhar_grafico(filtros, lista_processos, resultados):
    try:
        import matplotlib
        matplotlib.use("Agg")  
        import matplotlib.pyplot as plt
    except Exception:
        print("matplotlib nao instalado; grafico nao gerado (a tabela foi salva).")
        return

    plt.figure(figsize=(8, 5))
    for filtro in filtros:
        xs = [1] + lista_processos
        ys = [resultados[(filtro, x)]["estatisticas"]["media"] for x in xs]
        plt.plot(xs, ys, marker="o", label=filtro)

    plt.xscale("log", base=2)
    plt.xticks([1] + lista_processos, ["1 (seq)"] + [str(x) for x in lista_processos])
    plt.xlabel("Numero de processos")
    plt.ylabel("Tempo medio (s)")
    plt.title("Tempo por numero de processos")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig("tempo_por_processos.png", dpi=130)
    print("Grafico salvo em tempo_por_processos.png")


if __name__ == "__main__":
    main()
