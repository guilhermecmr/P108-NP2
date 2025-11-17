from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class Parametro:
    nome: str
    rotulo: str
    valor_padrao: object = ""
    minimo: float | None = None


class ModeloFila(ABC):
    @property
    @abstractmethod
    def nome(self) -> str:
        ...

    @abstractmethod
    def parametros_entrada(self) -> List[Parametro]:
        ...

    @abstractmethod
    def calcular(self, **kwargs: Any) -> Dict[str, Any]:
        ...