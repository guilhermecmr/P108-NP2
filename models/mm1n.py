from .base_model import ModeloFila, Parametro
import math

'''
-Script responsável pelos cálculos do modelo M/M/1/N

-Parâmetros:
N: tamanho da população                 custo_espera: custo por cliente em espera
λ: taxa de chegada                       custo_servico: custo de serviço
µ: taxa de atendimento                   w : tempo médio gasto no sistema
ρ: taxa de ocupação do sistema           Wq: tempo médio gasto na fila

-Fórmulas utilizadas:
P0 = 1 / Σ ( (λ^n * (N!)) / (µ^n * (N - n)!) ) , para n = 0, 1, 2, ..., N
Pn = ( (λ^n * (N!)) / (µ^n * (N - n)!) ) * P0 , para n = 0, 1, 2, ..., N
L = Σ ( n * Pn ) , para n = 0, 1, 2, ..., N
Lq = L - (1 - P0)       λ̄ = λ * (N - L)       
W = L / λ̄ , se λ̄ > 0       Wq = Lq / λ̄ , se λ̄ > 0
Custo Total = (custo_espera * L) + (custo_servico * (1 - P0))
λ = n de usuários / intervalo de tempo         µ = n de atendimentos / intervalo de tempo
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

# Função principal do modelo M/M/1/N
def mm1n(lambda_, mi, n, custo_espera, custo_servico):
    # Validação dos parâmetros de entrada
    if lambda_ <= 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if n <= 0:
        return {"Erro": "N deve ser maior que 0"}
    if custo_espera < 0 or custo_servico < 0:
        return {"Erro": "Custos devem ser maiores ou iguais a 0"}

    # Funciona para os slides:
    # Cálculo dos parâmetros do modelo M/M/1/N
    N = n  

    rho = lambda_ / mi
    soma = 0.0
    for k in range(N + 1):
        coef = math.factorial(N) / math.factorial(N - k)
        soma += coef * (rho ** k)
    P0 = 1.0 / soma

    probabilidades = []
    for k in range(N + 1):
        coef = math.factorial(N) / math.factorial(N - k)
        Pk = coef * (rho ** k) * P0
        probabilidades.append(Pk)

    probabilidades_formatadas = {
        f"{i}": probabilidades[i] for i in range(N + 1)
    }

    Lq = N - ((lambda_ + mi) / lambda_) * (1 - P0)
    L = N - (mi / lambda_) * (1 - P0)

    lambda_efetiva = lambda_ * (N - L)

    if lambda_efetiva > 0:
        W = L / lambda_efetiva
        Wq = Lq / lambda_efetiva
    else:
        W = 0.0
        Wq = 0.0

    custo_total = custo_espera * L + custo_servico * (1 - P0)

    '''
    # Funciona para a lista:
    # Cálculo dos parâmetros do modelo M/M/1/N
    probabilidades = [1.0]
    soma_norm = 1.0

    for estado in range(1, n + 1):
        P_anterior = probabilidades[estado - 1]
        P_atual = P_anterior * (lambda_ * (n - (estado - 1))) / mi
        probabilidades.append(P_atual)
        soma_norm += P_atual

    probabilidades = [p / soma_norm for p in probabilidades]

    L = 0.0
    for i, p in enumerate(probabilidades):
        L += i * p

    Lq = L - (1 - probabilidades[0])

    taxa_processamento = lambda_ * (n - L)

    if taxa_processamento > 0:
        W = L / taxa_processamento
        Wq = Lq / taxa_processamento
    else:
        W = 0.0
        Wq = 0.0

    probabilidades_formatadas = {
        f"{i}": probabilidades[i] for i in range(n + 1)
    }

    custo_total = custo_espera * L + custo_servico * (1 - probabilidades[0]) # Considerando apenas o periodo de atividade do servidor
    '''

    # Resultados do modelo
    resultados = {
        "Lista de probabilidades de clientes no sistema": probabilidades_formatadas,
        "\nNúmero médio de clientes no sistema (L)": L,
        "\nNúmero médio de clientes na fila (Lq)": Lq,
        "\nTempo médio gasto no sistema (W)": W,
        "\nTempo médio gasto na fila (Wq)": Wq,
        "\nCusto total": custo_total,
    }

    return arredondar(resultados)

# Classe do modelo M/M/1/N
class MM1NModelo(ModeloFila):
    @property
    def nome(self):
        return "M/M/1/N" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("tamanho_populacao", "Tamanho da população (N)", ""),
            Parametro("custo_espera", "Custo de espera por cliente", ""),
            Parametro("custo_servico", "Custo de serviço", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mm1n(
            float(k["lambda_"]),
            float(k["mi"]),
            int(k["tamanho_populacao"]),
            float(k["custo_espera"]),
            float(k["custo_servico"]),
        )