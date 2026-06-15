def calcular_particao(altura, n_processos, largura):
    base = altura // n_processos
    resto = altura % n_processos
    linhas_por_processo = [base + (1 if r < resto else 0) for r in range(n_processos)]

    counts = [linhas * largura for linhas in linhas_por_processo]
    deslocamentos = [0] * n_processos
    for r in range(1, n_processos):
        deslocamentos[r] = deslocamentos[r - 1] + counts[r - 1]

    return linhas_por_processo, counts, deslocamentos
