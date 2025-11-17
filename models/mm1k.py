from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/M/1/K

-Parâmetros:
K: capacidade máxima do sistema           custo_espera: custo por cliente presente no sistema
λ: taxa média de chegada                  custo_servico: custo de serviço
µ: taxa média de atendimento              L : número médio de clientes no sistema
ρ: taxa de ocupação do sistema            Lq: número médio de clientes na fila
λ̄: taxa efetiva de chegada                W : tempo médio gasto no sistema
Wq: tempo médio gasto na fila

-Fórmulas utilizadas:
ρ  = λ / µ
P0 = (1 - ρ) / (1 - ρ^(K + 1)), se ρ ≠ 1          P0 = 1 / (K + 1), se ρ = 1
Pn = P0 * ρ^n , para n = 0, 1, ..., K             PK = P0 * ρ^K
λ̄ = λ * (1 - PK)
L  = ρ / (1 - ρ) - (K + 1)ρ^(K + 1) / (1 - ρ^(K + 1)), se ρ ≠ 1     L = K / 2, se ρ = 1
Lq = L - (1 - P0)
W  = L  / λ̄ , se λ̄ > 0                           Wq = Lq / λ̄ , se λ̄ > 0
Custo total = custo_espera * L + custo_servico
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

# Função principal do modelo M/M/1/K
def mm1k(lambda_, mi, k, custo_espera, custo_servico):
    # Validação dos parâmetros de entrada
    if lambda_ <= 0:
        return {"Erro": "λ deve ser maior que 0"}
    if mi <= 0:
        return {"Erro": "µ deve ser maior que 0"}
    if k < 0:
        return {"Erro": "K deve ser maior ou igual a 0"}
    if custo_espera < 0 or custo_servico < 0:
        return {"Erro": "Custos devem ser maiores ou iguais a 0"}

    # Cálculo dos parâmetros do modelo M/M/1/K
    rho = lambda_ / mi

    if rho == 1:
        P_n_0 = 1 / (k + 1)
    else:
        P_n_0 = (1 - rho) / (1 - rho ** (k + 1))

    probabilidades = []
    for i in range(k + 1):
        probabilidades.append(P_n_0 * (rho ** i))

    probabilidades_formatadas = {
        f"{i}": probabilidades[i] for i in range(k + 1)
    }

    P_k = probabilidades[k]
    taxa_efetiva = lambda_ * (1 - P_k)

    if rho == 1:
        L = k / 2
    else:
        L = (rho / (1 - rho) - (k + 1) * (rho ** (k + 1)) / (1 - rho ** (k + 1)))

    Lq = L - (1 - P_n_0)

    if taxa_efetiva > 0:
        W = L / taxa_efetiva
        Wq = Lq / taxa_efetiva
    else:
        W = 0.0
        Wq = 0.0

    custo_total = custo_espera * L + custo_servico * 1 ###

    # Retorno dos resultados em um dicionário
    resultados = {
        "Taxa de Ocupação (ρ)": rho, 
        "\nLista de probabilidades de clientes no sistema": probabilidades_formatadas,
        "\nNúmero médio de clientes no sistema (L)": L,
        "\nNúmero médio de clientes na fila (Lq)": Lq,
        "\nTempo médio gasto no sistema (W)": W,
        "\nTempo médio gasto na fila (Wq)": Wq,
        "\nTaxa efetiva de chegada (λ̄ )": taxa_efetiva,
        "\nCusto total": custo_total,
    }

    return arredondar(resultados)

# Classe do modelo M/M/1/K
class MM1KModelo(ModeloFila):
    @property
    def nome(self):
        return "M/M/1/K" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("capacidade_maxima", "Capacidade máxima (K)", ""),
            Parametro("custo_espera", "Custo de espera por cliente", ""),
            Parametro("custo_servico", "Custo de serviço", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mm1k(
            float(k["lambda_"]),
            float(k["mi"]),
            int(k["capacidade_maxima"]),
            float(k["custo_espera"]),
            float(k["custo_servico"]),
        )