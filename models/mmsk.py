import math
from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/M/s/K 

-Parâmetros:
K: capacidade máxima do sistema                custo_espera : custo por cliente em espera
λ: taxa de chegada                             custo_servico: custo por servidor
µ: taxa de atendimento por servidor            W : tempo médio gasto no sistema
s: número de servidores                        Wq: tempo médio gasto na fila
ρ: taxa de ocupação do sistema                 L : número médio de clientes no sistema
P0: probabilidade de haver 0 clientes          Lq: número médio de clientes na fila

-Fórmulas utilizadas:
a = λ / µ, ρ = λ / (sµ)
P0 = \Big[ Σ_{n=0}^{s-1} a^n / n!  +  (a^s / s!) * (1 - ρ^{K-s+1}) / (1 - ρ) \Big]^{-1}
P(n) = (a^n / n!) * P0, 0 ≤ n <  s
P(n) = (a^n / (s! * s^{n-s})) * P0, s ≤ n ≤ K
Pk = P(K),  λ̄ = λ (1 - Pk)
L  = Σ_{n=0}^{K} n * P(n)
Lq = P0 * a^s * ρ * [1 - ρ^{K-s} (K - s + 1 - (K - s)ρ)] / [s! * (1 - ρ)^2]
W  = L  / λ̄  (se λ̄ > 0)              Wq = Lq / λ̄  (se λ̄ > 0)
λ_perdida = λ * Pk
Custo total = custo_espera * L + custo_servico * s
λ = n de usuários / intervalo de tempo      µ = n de atendimentos / intervalo de tempo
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

# Função principal do modelo M/M/s>1/K
def mmsk(lambda_, mi, k, servidores, custo_espera, custo_servico):
    # Validação dos parâmetros de entrada
    if lambda_ <= 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if servidores <= 0:
        return {"Erro": "Número de servidores deve ser maior que 0"}
    if k < 0:
        return {"Erro": "K deve ser maior ou igual a 0"}
    if custo_espera < 0 or custo_servico < 0:
        return {"Erro": "Custos devem ser maiores ou iguais a 0"}

    # Cálculo dos parâmetros do modelo M/M/s>1/K
    rho = lambda_ / (servidores * mi)
    a = lambda_ / mi

    soma1 = 0.0
    for i in range(servidores):
        soma1 += (a ** i) / math.factorial(i)

    if rho == 1:
        soma2 = k - servidores + 1
    else:
        soma2 = (a ** servidores / math.factorial(servidores)) * ((1 - rho ** (k - servidores + 1)) / (1 - rho))

    P_n_0 = 1 / (soma1 + soma2)

    probabilidades = []
    for estado in range(k + 1):
        if estado < servidores:
            p = (a ** estado / math.factorial(estado)) * P_n_0
        else:
            p = (a ** estado / (math.factorial(servidores) * (servidores ** (estado - servidores)))) * P_n_0
        probabilidades.append(p)

    probabilidades_formatadas = {
        f"{i}": probabilidades[i] for i in range(k + 1)
    }

    P_k = probabilidades[k]
    taxa_efetiva = lambda_ * (1 - P_k)

    if rho == 1:
        Lq = 0.0
    else:
        resto = k - servidores
        numerador = (P_n_0 * (a ** servidores) * rho * (1 - rho ** resto * (resto + 1 - resto * rho)))
        denominador = math.factorial(servidores) * (1 - rho) ** 2
        Lq = numerador / denominador

    L = 0.0
    for i, p in enumerate(probabilidades):
        L += i * p

    if taxa_efetiva > 0:
        W = L / taxa_efetiva
        Wq = Lq / taxa_efetiva
    else:
        W = 0.0
        Wq = 0.0

    numero_medio_servidores_ocupados = 0.0
    for i, p in enumerate(probabilidades):
        numero_medio_servidores_ocupados += min(i, servidores) * p

    taxa_perdida = lambda_ * P_k

    custo_total = custo_espera * L + custo_servico * servidores ###

    # Retorno dos resultados em um dicionário
    resultados = {
        "Taxa de Ocupação (ρ)": rho,
        "\nLista de probabilidades de clientes no sistema": probabilidades_formatadas, 
        "\nNúmero médio de clientes no sistema (L)": L, 
        "\nNúmero médio de clientes na fila (Lq)": Lq, 
        "\nTempo médio gasto no sistema (W)": W, 
        "\nTempo médio gasto na fila (Wq)": Wq, 
        "\nTaxa efetiva de chegada (λ̄ )": taxa_efetiva, 
        "\nTaxa de chegadas bloqueadas (λ perdida)": taxa_perdida,
        "\nCusto total": custo_total, 
    }

    return arredondar(resultados)

# Classe do modelo M/M/s>1/K
class MMSKModelo(ModeloFila):
    @property
    def nome(self):
        return "M/M/s>1/K" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("servidores", "Número de servidores (s)", ""),
            Parametro("capacidade_maxima", "Capacidade máxima (K)", ""),
            Parametro("custo_espera", "Custo de espera por cliente", ""),
            Parametro("custo_servico", "Custo de serviço", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mmsk(
            float(k["lambda_"]),
            float(k["mi"]),
            int(k["capacidade_maxima"]),
            int(k["servidores"]),
            float(k["custo_espera"]),
            float(k["custo_servico"]),
        )