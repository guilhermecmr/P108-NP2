import math
from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/M/s

-Parâmetros:
λ: taxa de chegada                                  L: número médio de clientes no sistema
µ: taxa de atendimento por servidor                 Lq: número médio de clientes na fila
s: número de servidores                             W: tempo médio no sistema
ρ: taxa de ocupação do sistema                      Wq: tempo médio na fila
t: tempo para cálculo de probabilidades             P0: probabilidade do sistema vazio
n: número de clientes para cálculo de P(n)          r: limite para cálculo de P(n > r)

-Fórmulas utilizadas:
a = λ / µ
ρ = λ / (sµ)
P0 = [ Σ_{k=0}^{s-1} (a^k / k!)  +  (a^s / (s! (1 - ρ))) ]^{-1}
P(fila) = (a^s / (s! (1 - ρ))) * P0
Lq = P(fila) * ρ / (1 - ρ)
L  = Lq + a
Wq = Lq / λ
W  = Wq + 1/µ
P(W > t)  = e^{-µt} * [ 1 + (a^s / (s! (1 - ρ))) * (1 - e^{-µ(s-ρs)t}) / (s - ρs) ]
P(Wq > t) = (1 - Σ_{k=0}^{s-1} (a^k/k!) P0 ) * e^{-µ(s - ρs)t}
P(n) = (a^n / n!) * P0, se n < s
P(n) = (a^n / (s! * s^{n-s})) * P0, se n ≥ s
P(n > r) = 1 - Σ_{k=0}^{r} P(k)
λ = n de chegadas / tempo          µ = n de atendimentos / tempo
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

# Função principal do modelo M/M/s>1
def mms(lambda_, mi, servidores, tempo_w, tempo_wq, n, r):
    # Validação dos parâmetros de entrada
    if mi * servidores <= lambda_:
        return {"Erro": "λ deve ser menor que s * µ"}
    if lambda_ < 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if servidores <= 0:
        return {"Erro": "Número de servidores deve ser maior que 0"}
    if n < 0:
        return {"Erro": "Número de clientes (n) deve ser maior ou igual a 0"}
    if tempo_w < 0 or tempo_wq < 0:
        return {"Erro": "Tempos devem ser maiores ou iguais a 0"}

    # Cálculo dos parâmetros do modelo M/M/s>1
    rho = lambda_ / (servidores * mi) 
    a = lambda_ / mi

    soma = 0.0
    for k in range(servidores):
        soma += (a ** k) / math.factorial(k)

    ultimo = (a ** servidores) / math.factorial(servidores) * (1 / (1 - rho))
    P_n_0 = 1 / (soma + ultimo)

    P_fila = ((a ** servidores) / math.factorial(servidores)) * \
        (1 / (1 - rho)) * P_n_0

    Lq = P_fila * rho / (1 - rho)
    L = Lq + a

    Wq = Lq / lambda_
    W = Wq + 1 / mi

    exp_w = math.exp(-mi * tempo_w)
    denominador_bracket = servidores - 1 - a

    if denominador_bracket == 0:
        PW_maior_t = exp_w
    else:
        numerador_bracket = 1 - math.exp(-mi * tempo_w * denominador_bracket)
        coef = P_n_0 * \
            (a ** servidores) / (math.factorial(servidores) * (1 - rho))
        PW_maior_t = exp_w * \
            (1 + coef * (numerador_bracket / denominador_bracket))

    soma_prob_wq_zero = 0.0
    for k in range(servidores):
        soma_prob_wq_zero += (a ** k / math.factorial(k)) * P_n_0

    PWq_maior_t = (1 - soma_prob_wq_zero) * math.exp(-mi * (servidores - rho * servidores) * tempo_wq)

    if n < servidores:
        P_n_exato = (
            a ** n / math.factorial(n)) * P_n_0
    else:
        P_n_exato = (a ** n / (math.factorial(servidores) * (servidores ** (n - servidores)))) * P_n_0

    soma_0_r = 0.0
    for k in range(r + 1):
        if k < servidores:
            Pk = (a ** k / math.factorial(k)) * P_n_0
        else:
            Pk = (a ** k / (math.factorial(servidores) * (servidores ** (k - servidores)))) * P_n_0
        soma_0_r += Pk
    P_mais_de_r = 1 - soma_0_r

    # Retorno dos resultados em um dicionário
    resultados = {
        "Taxa de Ocupação (ρ)": rho, 
        "\nProbabilidade de haver fila": P_fila,
        "\nProbabilidade de haver 0 cliente no sistema": P_n_0, 
        "\nProbabilidade de haver n clientes no sistema": P_n_exato,
        "\nProbabilidade do número de clientes n > r": P_mais_de_r,
        "\nProbabilidade do tempo de espera no sistema (W) > t": PW_maior_t, 
        "\nProbabilidade do tempo de espera na fila (Wq) > t": PWq_maior_t, 
        "\nNúmero médio de clientes no sistema (L)": L,
        "\nNúmero médio de clientes na fila (Lq)": Lq, 
        "\nTempo médio gasto no sistema (W)": W,
        "\nTempo médio gasto na fila (Wq)": Wq
    }

    return arredondar(resultados)

# Classe do modelo M/M/s>1
class MMSModelo(ModeloFila):
    @property
    def nome(self):
        return "M/M/s>1" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("tempo_w", "Tempo de espera no sistema P(W > t)", ""),
            Parametro("tempo_wq", "Tempo de espera na fila P(Wq > t)", ""),
            Parametro("n", "Número de clientes no sistema (n)", ""),
            Parametro("r", "Valor de 'r' para P(n > r)", ""),
            Parametro("servidores", "Número de servidores (s)", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mms(
            float(k["lambda_"]),
            float(k["mi"]),
            int(k["servidores"]),
            float(k["tempo_w"]),
            float(k["tempo_wq"]),
            int(k["n"]),
            int(k["r"]),
        )