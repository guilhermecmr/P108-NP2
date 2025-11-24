import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont

from models.mm1 import MM1Modelo
from models.mms import MMSModelo
from models.mm1k import MM1KModelo
from models.mmsk import MMSKModelo
from models.mm1n import MM1NModelo
from models.mmsn import MMSNModelo
from models.mg1 import MG1Modelo
from models.prioridade_com_interrupcao import MMSPrioridadeComInterrupcaoModelo
from models.prioridade_sem_interrupcao import MMSPrioridadeSemInterrupcaoModelo


class JanelaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modelos de Filas")
        self.geometry("900x600")
        self.font_size = 10
        self.font_ui = tkfont.Font(size=self.font_size)
        self.font_result = tkfont.Font(size=self.font_size)

        self.modelos = {
            "M/M/1": (MM1Modelo(), False),
            "M/M/s>1": (MMSModelo(), False),
            "M/M/1/K": (MM1KModelo(), False),
            "M/M/s>1/K": (MMSKModelo(), False),
            "M/M/1/N": (MM1NModelo(), False),
            "M/M/s>1/N": (MMSNModelo(), False),
            "M/G/1": (MG1Modelo(), False),
            "Prioridade com interrupção": (MMSPrioridadeComInterrupcaoModelo(), True),
            "Prioridade sem interrupção": (MMSPrioridadeSemInterrupcaoModelo(), True),
        }

        self.modelo_atual = None
        self.usa_classes = False

        self.frame_topo = tk.Frame(self)
        self.frame_topo.pack(fill="x", padx=10, pady=10)

        tk.Label(self.frame_topo, text="Modelo:", font=self.font_ui).pack(side="left")

        self.var_modelo = tk.StringVar()
        self.combo_modelo = ttk.Combobox(
            self.frame_topo,
            textvariable=self.var_modelo,
            values=list(self.modelos.keys()),
            state="readonly",
            width=40,
        )
        self.combo_modelo.pack(side="left", padx=10)
        self.combo_modelo.bind("<<ComboboxSelected>>", self.trocar_modelo)

        self.frame_centro = tk.Frame(self)
        self.frame_centro.pack(fill="both", expand=True, padx=10, pady=10)

        self.frame_entradas = tk.LabelFrame(self.frame_centro, text="Parâmetros", font=self.font_ui)
        self.frame_entradas.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.frame_resultados = tk.LabelFrame(self.frame_centro, text="Resultados", font=self.font_ui)
        self.frame_resultados.pack(side="right", fill="both", expand=True, padx=(5, 0))

        self.text_resultados = tk.Text(self.frame_resultados, wrap="word", state="disabled",
            font=self.font_result,)
        self.text_resultados.pack(fill="both", expand=True, padx=5, pady=5)

        self.font_size = 10
        self.text_resultados.configure(font=self.font_result)

        self.frame_bottom = tk.Frame(self)
        self.frame_bottom.pack(side="bottom", fill="x", pady=(0, 10), padx=10)

        self.spacer_left = tk.Frame(self.frame_bottom)
        self.spacer_left.pack(side="left", expand=True)

        self.botao_calcular = tk.Button(
            self.frame_bottom,
            text="Calcular",
            command=self.calcular_modelo,
            font=self.font_ui,
        )
        self.botao_calcular.pack(side="left")

        self.spacer_left = tk.Frame(self.frame_bottom)
        self.spacer_left.pack(side="left", expand=True)

        # Frame dos botões de zoom (encostados à direita)
        self.frame_zoom = tk.Frame(self.frame_bottom)
        self.frame_zoom.pack(side="right")

        self.botao_zoom_mais = tk.Button(
            self.frame_zoom,
            text="+",
            width=3,
            command=lambda: self.ajustar_fonte(1),
            font=self.font_ui,
        )
        self.botao_zoom_mais.pack(side="left", padx=2)

        self.botao_zoom_menos = tk.Button(
            self.frame_zoom,
            text="-",
            width=3,
            command=lambda: self.ajustar_fonte(-1),
            font=self.font_ui,
        )
        self.botao_zoom_menos.pack(side="left", padx=2)

        self.entradas_parametros = {}
        self.entrada_num_classes = None
        self.frame_classes = None
        self.entradas_classes = []

    def limpar_entradas(self):
        for widget in self.frame_entradas.winfo_children():
            widget.destroy()
        self.entradas_parametros = {}
        self.entrada_num_classes = None
        self.frame_classes = None
        self.entradas_classes = []

    def trocar_modelo(self, event=None):
        nome = self.var_modelo.get()
        if not nome:
            return
        self.limpar_entradas()

        modelo, usa_classes = self.modelos[nome]
        self.modelo_atual = modelo
        self.usa_classes = usa_classes

        if not usa_classes:
            param_label_frame = tk.Frame(self.frame_entradas)
            param_label_frame.pack(fill="x", padx=5, pady=5)

            for i, parametro in enumerate(self.modelo_atual.parametros_entrada()):
                frame_linha = tk.Frame(self.frame_entradas)
                frame_linha.pack(fill="x", padx=5, pady=2)

                tk.Label(frame_linha, text=parametro.rotulo, anchor="w", width=30, font=self.font_ui).pack(side="left")
                entrada = tk.Entry(frame_linha, font=self.font_ui)
                entrada.pack(side="left", fill="x", expand=True)
                if parametro.valor_padrao not in (None, ""):
                    entrada.insert(0, str(parametro.valor_padrao))
                self.entradas_parametros[parametro.nome] = entrada
        else:
            frame_geral = tk.Frame(self.frame_entradas)
            frame_geral.pack(fill="x", padx=5, pady=5)

            frame_mi = tk.Frame(frame_geral)
            frame_mi.pack(fill="x", pady=2)
            tk.Label(frame_mi, text="Taxa de serviço (µ)", width=30, anchor="w", font=self.font_ui).pack(side="left")
            entrada_mi = tk.Entry(frame_mi, font=self.font_ui)
            entrada_mi.pack(side="left", fill="x", expand=True)
            self.entradas_parametros["mi"] = entrada_mi

            frame_s = tk.Frame(frame_geral)
            frame_s.pack(fill="x", pady=2)
            tk.Label(frame_s, text="Número de servidores (s)", width=30, anchor="w", font=self.font_ui).pack(side="left")
            entrada_s = tk.Entry(frame_s, font=self.font_ui)
            entrada_s.pack(side="left", fill="x", expand=True)
            self.entradas_parametros["servidores"] = entrada_s

            frame_nclasses = tk.Frame(frame_geral)
            frame_nclasses.pack(fill="x", pady=2)
            tk.Label(frame_nclasses, text="Número de classes", width=30, anchor="w", font=self.font_ui).pack(side="left")
            self.entrada_num_classes = tk.Entry(frame_nclasses, font=self.font_ui)
            self.entrada_num_classes.pack(side="left", fill="x", expand=True)

            botao_definir = tk.Button(
                frame_geral,
                text="Definir classes",
                command=self.definir_classes,
                font=self.font_ui,
            )
            botao_definir.pack(pady=5)

            self.frame_classes = tk.LabelFrame(self.frame_entradas, text="Taxas de chegada por classe (λi)")
            self.frame_classes.pack(fill="both", expand=True, padx=5, pady=5)

    def definir_classes(self):
        if self.frame_classes is None:
            return
        for widget in self.frame_classes.winfo_children():
            widget.destroy()
        self.entradas_classes = []

        try:
            n = int(self.entrada_num_classes.get())
        except (TypeError, ValueError):
            messagebox.showerror("Erro", "Número de classes inválido")
            return

        if n <= 0:
            messagebox.showerror("Erro", "Número de classes deve ser positivo")
            return

        for i in range(n):
            frame_linha = tk.Frame(self.frame_classes)
            frame_linha.pack(fill="x", padx=5, pady=2)

            tk.Label(frame_linha, text=f"Classe {i+1} - λ{i+1}", width=20, anchor="w", font=self.font_ui).pack(side="left")
            entrada = tk.Entry(frame_linha, font=self.font_ui)
            entrada.pack(side="left", fill="x", expand=True)
            self.entradas_classes.append(entrada)

    def calcular_modelo(self):
        if self.modelo_atual is None:
            messagebox.showwarning("Aviso", "Selecione um modelo.")
            return

        try:
            if not self.usa_classes:
                dados = {}
                for parametro in self.modelo_atual.parametros_entrada():
                    valor_str = self.entradas_parametros[parametro.nome].get()
                    if valor_str == "":
                        valor_str = "0"
                    dados[parametro.nome] = valor_str
                resultado = self.modelo_atual.calcular(**dados)
            else:
                if not self.entradas_classes:
                    messagebox.showerror("Erro", "Defina as classes primeiro.")
                    return

                taxas = []
                for entrada in self.entradas_classes:
                    valor = entrada.get().strip()
                    if valor == "":
                        valor = "0"
                    taxas.append(float(valor))

                mi = float(self.entradas_parametros["mi"].get())
                servidores = int(self.entradas_parametros["servidores"].get())

                dados = {
                    "lambdas_": ",".join(str(v) for v in taxas),
                    "mi": str(mi),
                    "servidores": str(servidores),
                }

                resultado = self.modelo_atual.calcular(**dados)

            self.mostrar_resultados(resultado)
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao calcular:\n{e}")

    def ajustar_fonte(self, delta):
        nova = max(8, min(22, self.font_size + delta))
        if nova == self.font_size:
            return

        self.font_size = nova
        self.font_ui.configure(size=self.font_size)
        self.font_result.configure(size=self.font_size)
    
    def mostrar_resultados(self, resultado):
        self.text_resultados.configure(state="normal")
        self.text_resultados.delete("1.0", tk.END)

        def escrever_dict(d, indent=0):
            espacos = " " * indent
            if isinstance(d, dict):
                for chave, valor in d.items():
                    if isinstance(valor, dict):
                        self.text_resultados.insert(tk.END, f"{espacos}{chave}:\n")
                        escrever_dict(valor, indent + 4)
                    else:
                        self.text_resultados.insert(tk.END, f"{espacos}{chave}: {valor}\n")
            else:
                self.text_resultados.insert(tk.END, f"{espacos}{d}\n")

        escrever_dict(resultado)

        self.text_resultados.configure(state="disabled")
