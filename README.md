# Modelos de Filas (Queueing Models)

Aplicativo em Python para estudar e simular modelos clássicos de filas.  
A interface permite escolher o modelo, informar parâmetros e visualizar as principais medidas de desempenho, como **L, Lq, W, Wq, ρ** e probabilidades.

## Modelos Implementados
- M/M/1
- M/M/s>1
- M/M/1/K
- M/M/s>1/K
- M/M/1/N
- M/M/s>1/N
- M/G/1
- Modelos com prioridade (com ou sem interrupção)

Todos os modelos estão organizados modularmente em arquivos separados dentro da pasta `modelos/`.

## Requisitos
- Python 3.10+
- Apenas bibliotecas da biblioteca padrão (stdlib), incluindo `tkinter` para interface gráfica.

## Estrutura Geral do Projeto
```
.
├── base_model.py
├── modelos/
│   ├── mm1.py
│   ├── mms.py
│   ├── mm1k.py
│   ├── mmsk.py
│   ├── mm1n.py
│   ├── mmsn.py
│   ├── mg1.py
│   ├── prioridade_interrupcao.py
│   └── prioridade_sem_interrupcao.py
├── main.py
└── README.md
```

## Como Executar
1. Instale Python 3.10+  
2. (Opcional) Crie um ambiente virtual:
   ```bash
   python -m venv venv
   ```
3. Execute o programa:
   ```bash
   python main.py
   ```

A interface será aberta, permitindo escolher o modelo, inserir parâmetros e calcular as métricas.

## Como Adicionar Novos Modelos
Crie um novo arquivo dentro de `modelos/`, implemente a função de cálculo e uma classe que herda de `ModeloFila`, seguindo o padrão dos modelos existentes.
