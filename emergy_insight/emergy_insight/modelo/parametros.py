from typing import Dict, List, Optional

# Classe que armazena os parâmetros de cálculo para a análise emergética.
# Inclui a definição da fronteira do sistema, a base de Valores Unitários de Emergia (UEVs)
# e quais índices emergéticos devem ser calculados.
class ParametrosCalculo:
    """
    Armazena os parâmetros de configuração necessários para executar a análise emergética.

    Atributos:
        fronteira_sistema (Optional[str]): Descrição ou identificação da fronteira do sistema em análise.
        base_uevs (Dict[str, float]): Dicionário contendo os Valores Unitários de Emergia (UEVs).
                                     A chave é o nome ou identificador do recurso/fluxo, o valor é o UEV em sej/unidade.
        indices_selecionados (List[str]): Lista dos nomes dos índices emergéticos a serem calculados
                                        (e.g., ['NEYR', 'ELR', 'ESI']).
    """
    def __init__(self):
        """
        Inicializa os parâmetros de cálculo com valores padrão (vazios).
        """
        # Atributo: fronteira_sistema (Optional[str]) - Define a delimitação do sistema em análise. Inicialmente None.
        self.fronteira_sistema: Optional[str] = None
        # Atributo: base_uevs (Dict[str, float]) - Dicionário para armazenar os UEVs, essenciais para converter
        # quantidades físicas/monetárias em emergia. Inicialmente vazio.
        self.base_uevs: Dict[str, float] = {}
        # Atributo: indices_selecionados (List[str]) - Lista dos nomes dos índices que o usuário deseja
        # obter como resultado da análise. Inicialmente vazia.
        self.indices_selecionados: List[str] = []

    # Método para definir a string que descreve a fronteira do sistema.
    def set_fronteira(self, fronteira: str):
        """
        Define a descrição da fronteira do sistema em análise.

        Args:
            fronteira (str): A string descrevendo a fronteira.
        """
        # Atributo: fronteira_sistema (str) - Define o valor do atributo fronteira_sistema.
        self.fronteira_sistema = fronteira

    # Método para adicionar ou atualizar um Valor Unitário de Emergia (UEV) na base.
    # Se o item já existir, seu UEV será atualizado.
    def adicionar_uev(self, item: str, valor: float):
        """
        Adiciona ou atualiza um Valor Unitário de Emergia (UEV) na base de dados.

        Args:
            item (str): O nome ou identificador do recurso/fluxo (chave no dicionário).
            valor (float): O valor do UEV em sej/unidade do item.
        """
        # Atributo: base_uevs (Dict[str, float]) - Adiciona ou atualiza um par chave-valor no dicionário base_uevs.
        self.base_uevs[item] = valor

    # Método para recuperar o Valor Unitário de Emergia (UEV) para um determinado item.
    def get_uev(self, item: str) -> Optional[float]:
        """
        Recupera o Valor Unitário de Emergia (UEV) para um determinado item.

        Args:
            item (str): O nome ou identificador do recurso/fluxo.

        Returns:
            Optional[float]: O valor do UEV se encontrado, None caso contrário.
        """
        # Retorna o valor associado à chave 'item' no dicionário base_uevs.
        # Usa .get() com valor padrão None para evitar KeyError se a chave não existir.
        return self.base_uevs.get(item)