# Benchmark de Processamento de Imagens: Sequencial vs Paralelo (MPI)

Este projeto implementa e compara o desempenho da aplicação de filtros de processamento de imagem (Média e Mediana 3x3) utilizando duas abordagens: uma execução **sequencial** padrão e uma execução **paralela** utilizando o padrão MPI (Message Passing Interface) através da biblioteca `mpi4py`.

O objetivo principal é medir o *speedup* e a eficiência da paralelização ao dividir a carga de trabalho de processamento de uma imagem entre múltiplos processos.

## 🚀 Funcionalidades

* **Filtros de Imagem:** Implementação otimizada com `numpy` de filtros de Média 3x3 e Mediana 3x3 com replicação de borda.
* **Geração de Imagens Sintéticas:** Script para criar imagens em escala de cinza com ruído (salt and pepper) para testes.
* **Processamento Paralelo:** Divisão inteligente das linhas da imagem entre os processos (distribuição de carga) e tratamento de "halos" (bordas sobrepostas) para garantir a corretude na união das partes.
* **Benchmarking Automatizado:** Orquestrador que executa múltiplas repetições, descarta aquecimentos (warm-up), remove *outliers* de tempo e gera estatísticas (média, variância).
* **Geração de Relatórios:** Criação automática de tabelas comparativas (`.csv` e `.md`) e gráficos de desempenho (`.png`).
* **Testes de Corretude:** Script de validação para garantir que o resultado da execução paralela é bit-a-bit idêntico ao da execução sequencial.

## 📂 Estrutura de Arquivos

* `filtros.py`: Contém a lógica matemática dos filtros espaciais (média e mediana).
* `gerar_imagem.py`: Utilitário para gerar uma imagem de teste (`imagem.png`) com dimensões e níveis de ruído customizáveis.
* `sequencial.py`: Aplica um filtro selecionado de forma linear/sequencial.
* `paralelo_mpi.py`: Aplica um filtro dividindo a imagem em blocos distribuídos via MPI.
* `particao.py`: Lógica para calcular a divisão justa das linhas da imagem entre os nós de processamento.
* `benchmark.py`: Script principal que orquestra a execução de testes sequenciais e paralelos (com 2, 4 e 8 processos, etc.), gera tabelas e plota o gráfico de speedup.
* `bench_utils.py`: Funções auxiliares para leitura/escrita de JSON, remoção de outliers via IQR e cálculo de estatísticas.
* `teste_corretude.py`: Suíte de testes automatizados simulando o paralelismo para atestar a precisão matemática da divisão e junção da imagem.

## 🛠️ Pré-requisitos

Para rodar o projeto, você precisará ter o Python instalado, além de uma implementação do MPI no seu sistema operacional (como OpenMPI no Linux/macOS ou Microsoft MPI no Windows).

### Bibliotecas Python

Instale as dependências via `pip`:

```bash
pip install numpy mpi4py opencv-python matplotlib
