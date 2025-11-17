from .base_model import ModeloFila, Parametro

'''
-Script responsável pelos cálculos do modelo M/G/1

-Parâmetros:
σ²: Variância do tempo de serviço        L: número médio de clientes no sistema
λ: taxa de chegada                       Lq: número médio de clientes na fila
µ: taxa de atendimento                   W: tempo médio gasto no sistema
ρ: taxa de ocupação do sistema           Wq: tempo médio gasto na fila
t: tempo de espera                       

-Fórmulas utilizadas:
Lq = (λ² * σ² + ρ²) / (2(1 - ρ))        Wq = Lq / λ
L = ρ + Lq                              W = Wq + (1 / µ)
P(0) = 1 - ρ                            ρ = λ / µ
λ = n de usuários / intervalo de tempo         µ = n de atendimentos / intervalo de tempo 
σ² = 1/µ², quando o tempo de serviço é exponencialmente distribuído
σ² = 0, quando o tempo de serviço é determinístico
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

# Função principal do modelo M/G/1
def mg1(lambda_, mi, variancia):
    if lambda_ <= 0:
        return {"Erro": "Taxa de chegada deve ser maior que zero"}
    if mi <= 0:
        return {"Erro": "Taxa de serviço deve ser maior que zero"}
    if variancia < 0:
        return {"Erro": "Variância do tempo de serviço deve ser maior ou igual a zero"}
    
    # Cálculo dos parâmetros do modelo M/G/1
    rho = lambda_ / mi
    if rho >= 1:
        return {"Erro": "A taxa de chegada deve ser menor que a taxa de serviço"}

    Lq = ((lambda_ ** 2) * variancia + rho ** 2) / (2 * (1 - rho)) 
    Wq = Lq / lambda_
    W = Wq + 1 / mi
    L = rho + Lq
    P0 = 1 - rho

    # Retorno dos resultados em um dicionário
    resultados = {
        "Taxa de Ocupação (ρ)": rho,
        "\nProbabilidade de haver 0 cliente no sistema": P0,
        "\nNúmero médio de clientes no sistema (L)": L,
        "\nNúmero médio de clientes na fila (Lq)": Lq,
        "\nTempo médio gasto no sistema (W)": W,
        "\nTempo médio gasto na fila (Wq)": Wq,
    }

    return arredondar(resultados)

class MG1Modelo(ModeloFila):
    @property
    def nome(self):
        return "M/G/1" # Nome do modelo

    # Parâmetros de entrada do modelo
    def parametros_entrada(self):
        return [
            Parametro("lambda_", "Taxa de chegada (λ)", ""),
            Parametro("mi", "Taxa de serviço (µ)", ""),
            Parametro("variancia", "Variância do tempo de serviço (σ²)", ""),
        ]

    # Cálculo dos resultados do modelo
    def calcular(self, **k):
        return mg1(
            float(k["lambda_"]),
            float(k["mi"]),
            float(k["variancia"]),
        )