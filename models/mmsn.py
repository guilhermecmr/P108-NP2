import math
from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/M/s>1/N

-Parâmetros:
N: tamanho da população                  custo_espera: custo por cliente em espera
λ: taxa de chegada                       custo_servico: custo de serviço
µ: taxa de atendimento                   W : tempo médio gasto no sistema
s: número de servidores                  Wq: tempo médio gasto na fila
ρ: taxa de ocupação do sistema           Lq: número médio de clientes na fila
P0: probabilidade de haver 0 clientes no sistema

-Fórmulas utilizadas:
P0 = [Σ ( (λ^n * (N!)) / (µ^n * (N - n)!) ) , para n = 0, 1, ..., s-1  
    + Σ ( (λ^n * (N!)) / (µ^s * s^(n - s) * (N - n)!) ) , para n = s, ..., N ]^-1
Pn = ( (λ^n * (N!)) / (µ^n * (N - n)!) ) * P0 , para n = 0, 1, ..., s-1
Pn = ( (λ^n * (N!)) / (µ^s * s^(n - s) * (N - n)!) ) * P0 , para n = s, ..., N
L = Σ ( n * Pn ) , para n = 0, 1, 2, ..., N
Lq = L - (λ/µ) * (N - L)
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

# Função para arredondar valores
def arredondar(valor, casas=6):
    if isinstance(valor, float):
        return round(valor, casas)
    if isinstance(valor, dict):
        return {k: arredondar(v, casas) for k, v in valor.items()}
    if isinstance(valor, list):
        return [arredondar(v, casas) for v in valor]
    return valor

# Função principal do modelo M/M/s>1/N
def mmsn(lambda_, mi, servidores, n, custo_espera, custo_servico):
    # Validação dos parâmetros de entrada
    if lambda_ <= 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if servidores <= 0:
        return {"Erro": "Número de servidores deve ser maior que 0"}
    if n <= 0:
        return {"Erro": "Tamanho da população deve ser maior que 0"}
    if custo_espera < 0 or custo_servico < 0:
        return {"Erro": "Custos devem ser maiores ou iguais a 0"}

    # Funciona para os slides:
    # Cálculo dos parâmetros do modelo M/M/s>1/N
    rho = lambda_ / mi

    soma1 = 0.0
    for k in range(min(servidores, n + 1)):
        termo = (math.factorial(n) /
                (math.factorial(n - k) * math.factorial(k))) * (rho ** k)
        soma1 += termo

    soma2 = 0.0
    for k in range(servidores, n + 1):
        termo = (math.factorial(n) /
                (math.factorial(n - k) *
                math.factorial(servidores) *
                (servidores ** (k - servidores)))) * (rho ** k)
        soma2 += termo

    P0 = 1 / (soma1 + soma2)

    probabilidades = []
    for k in range(n + 1):
        if k <= servidores:
            Pk = (math.factorial(n) /
                (math.factorial(n - k) * math.factorial(k))) * (rho ** k) * P0
        else:
            Pk = (math.factorial(n) /
                (math.factorial(n - k) * math.factorial(servidores) *
                (servidores ** (k - servidores)))) * (rho ** k) * P0
        probabilidades.append(Pk)

    L = sum(i * probabilidades[i] for i in range(n + 1))

    Lq = L - rho * (n - L)

    lambda_barra = lambda_ * (n - L)

    W = L / lambda_barra if lambda_barra > 0 else 0

    Wq = Lq / lambda_barra if lambda_barra > 0 else 0

    probabilidades_formatadas = {f"{i}": probabilidades[i] for i in range(n+1)}

    custo_total = custo_espera * L + custo_servico * servidores

    '''
    # Funciona para a lista:
    # Cálculo dos parâmetros do modelo M/M/s>1/N
    rho = (n * lambda_) / (servidores * mi)

    razao = lambda_ / mi

    soma1 = 0.0
    limite1 = min(servidores, n + 1)
    for estado in range(limite1):
        if n >= estado:
            termo_fat = math.factorial(n) / (
                math.factorial(n - estado) * math.factorial(estado))
            soma1 += termo_fat * (razao ** estado)

    soma2 = 0.0
    if n >= servidores:
        for estado in range(servidores, n + 1):
            termo_fat = math.factorial(n) / (math.factorial(
                n - estado) * math.factorial(servidores)
                    * (servidores ** (estado - servidores)))
            soma2 += termo_fat * (razao ** estado)

    P_0 = 1 / (soma1 + soma2)

    # Função para calcular a probabilidade de estar em um determinado estado
    def prob_estado(estado):
        if estado < 0 or estado > n:
            return 0.0
        if estado <= servidores:
            termo_fat = math.factorial(n) / (
                math.factorial(n - estado) * math.factorial(estado))
            return termo_fat * (razao ** estado) * P_0
        else:
            termo_fat = math.factorial(n) / (math.factorial(n - estado)
                * math.factorial(servidores) * (servidores ** (estado - servidores)))
            return termo_fat * (razao ** estado) * P_0

    probabilidades = [prob_estado(i) for i in range(n + 1)]

    probabilidades_formatadas = {
        f"{i}": probabilidades[i] for i in range(n + 1)
    }

    L = 0.0
    for i, p in enumerate(probabilidades):
        L += i * p

    Lq = L - razao * (n - L)

    taxa_processamento = lambda_ * (n - L)

    if taxa_processamento > 0:
        W = L / taxa_processamento
        Wq = Lq / taxa_processamento
    else:
        W = 0.0
        Wq = 0.0

    custo_total = custo_espera * L + custo_servico * servidores'''

    # Retorno dos resultados em um dicionário
    resultados = {
        "Lista de probabilidades de clientes no sistema": probabilidades_formatadas,
        "\nNúmero médio de clientes no sistema (L)": L,
        "\nNúmero médio de clientes na fila (Lq)": Lq,
        "\nTempo médio gasto no sistema (W)": W,
        "\nTempo médio gasto na fila (Wq)": Wq,
        "\nCusto total": custo_total,
    }

    return arredondar(resultados)

# Classe do modelo M/M/s>1/N
class MMSNModelo(ModeloFila):
    @property
    def nome(self):
        return "M/M/s>1/N" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("servidores", "Número de servidores (s)", ""),
            Parametro("tamanho_populacao", "Tamanho da população (N)", ""),
            Parametro("custo_espera", "Custo de espera por cliente", ""),
            Parametro("custo_servico", "Custo de serviço", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mmsn(
            float(k["lambda_"]),
            float(k["mi"]),
            int(k["servidores"]),
            int(k["tamanho_populacao"]),
            float(k["custo_espera"]),
            float(k["custo_servico"]),
        )