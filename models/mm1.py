import math
from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/M/1 (fila simples com capacidade infinita).

-Parâmetros:
n: número de clientes considerado nas probabilidades P(N = n) e P(N ≤ n)
r: limiar para a probabilidade P(N > r)
λ: taxa média de chegada
µ: taxa média de atendimento
ρ: taxa de ocupação do sistema
t: tempo de espera usado em P(W > t) e P(Wq > t)
L: número médio de clientes no sistema
Lq: número médio de clientes na fila
W: tempo médio de permanência no sistema
Wq: tempo médio de espera na fila

-Fórmulas utilizadas:
ρ = λ / µ                            P(N = n)   = (1 - ρ) ρ^n
L  = λ / (µ - λ)                     P(N > r)   = ρ^(r + 1)
Lq = λ² / [µ(µ - λ)]                 P(N ≤ n)   = 1 - ρ^(n + 1)
W  = 1 / (µ - λ)                     P(W  > t)  = e^{-µ(1 - ρ)t}
Wq = λ / [µ(µ - λ)]                  P(Wq > t)  = ρ e^{-µ(1 - ρ)t}
L  = λ W ,   Lq = L - λ/µ           Wq = W - 1/µ
λ = (n de chegadas) / (intervalo de tempo)
µ = (n de atendimentos) / (intervalo de tempo)
'''

# Função para arredondar valores
def arredondar(valor, casas=6):
    if isinstance(valor, float):
        return round(valor, casas)
    if isinstance(valor, dict):
        return {k: arredondar(v, casas) for k, v in valor.items()}
    if isinstance(valor, list):
        return [arredondar(v, casas) for v in valor]
    return valor

# Função principal do modelo M/M/1
def mm1(lambda_, mi, tempo_w, tempo_wq, n, r):
    # Validação dos parâmetros de entrada
    if lambda_ <= 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if n < 0 or r < 0:
        return {"Erro": "Números de clientes (n) e (r) devem ser maiores ou iguais a zero"}
    if tempo_w < 0 or tempo_wq < 0:
        return {"Erro": "Os tempos devem ser maiores ou iguais a zero"}

    # Cálculo dos parâmetros do modelo M/M/1
    rho = lambda_ / mi
    L = lambda_ / (mi - lambda_)
    Lq = (lambda_ ** 2) / (mi * (mi - lambda_))
    W = 1 / (mi - lambda_)
    Wq = lambda_ / (mi * (mi - lambda_))
    P0 = 1 - rho
    P_occupied = rho
    PW_maior_t = math.exp(-mi * (1 - rho) * tempo_w)
    PWq_maior_t = rho * math.exp(-mi * (1 - rho) * tempo_wq)
    P_ate_n = 1 - rho ** (n + 1)
    P_n_exato = (rho ** n) * (1 - rho)
    P_mais_de_r = rho ** (r + 1)

    # Retorno dos resultados em um dicionário
    resultados = {
        "Taxa de Ocupação (ρ)": rho,
        "\nProbabilidade de haver n clientes no sistema": P_n_exato, 
        "\nProbabilidade do número de clientes n > r": P_mais_de_r,
        "\nProbabilidade de haver até n clientes": P_ate_n,
        "\nProbabilidade de que o sistema esteja ocioso": P0,
        "\nProbabilidade de que o sistema esteja ocupado": P_occupied, 
        "\nProbabilidade do tempo de espera no sistema (W) > t": PW_maior_t, 
        "\nProbabilidade do tempo de espera na fila (Wq) > t": PWq_maior_t, 
        "\nNúmero médio de clientes no sistema (L)": L, 
        "\nNúmero médio de clientes na fila (Lq)": Lq, 
        "\nTempo médio gasto no sistema (W)": W, 
        "\nTempo médio gasto na fila (Wq)": Wq, 
    }

    return arredondar(resultados)

# Classe do modelo M/M/1
class MM1Modelo(ModeloFila):
    @property
    def nome(self): 
        return "M/M/1" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self): 
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("tempo_w", "Tempo de espera no sistema P(W > t)", ""),
            Parametro("tempo_wq", "Tempo de espera na fila P(Wq > t)", ""),
            Parametro("n", "Número de clientes no sistema (n)", ""),
            Parametro("r", "Valor de 'r' para P(n > r)", "")
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k): 
        return mm1(
            float(k["lambda_"]),
            float(k["mi"]),
            float(k["tempo_w"]),
            float(k["tempo_wq"]),
            int(k["n"]),
            int(k["r"])
        )