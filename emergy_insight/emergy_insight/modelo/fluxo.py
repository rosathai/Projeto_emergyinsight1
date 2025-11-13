from typing import Optional, TYPE_CHECKING

# Importação condicional para evitar dependência circular durante a verificação de tipos.
# Fluxo importa Processo, Processo importa Fluxo. TYPE_CHECKING resolve isso.
if TYPE_CHECKING:
    from .processo import Processo

# Classe que representa um Fluxo de energia, material, serviço, etc., entre Processos.
# Fluxos são as conexões na rede emergética e onde os valores emergéticos são calculados.
class Fluxo:
    """
    Representa um fluxo (energia, material, serviço, etc.) entre processos em uma rede emergética.

    Atributos:
        id (str): Identificador único do fluxo.
        nome (str): Nome descritivo do fluxo.
        origem (Optional[Processo]): O processo de onde o fluxo se origina (pode ser None para entradas externas).
        destino (Optional[Processo]): O processo para onde o fluxo se dirige (pode ser None para saídas finais).
        quantidade (float): A quantidade do fluxo (em sua unidade natural).
        unidade (str): A unidade da quantidade (e.g., kg, kWh, hora, dólar).
        tipo (str): O tipo do fluxo (e.g., 'Energia', 'Material', 'Serviço', 'Dinheiro').
        emergia_calculada (Optional[float]): O valor de emergia solar equivalente calculado para este fluxo (em sej), None se não calculado.
        transformidade_calculada (Optional[float]): O valor da transformidade calculado para este fluxo (em sej/unidade), None se não calculado.
        uev_associado (Optional[float]): O Valor Unitário de Emergia (UEV) associado a este fluxo para cálculo (em sej/unidade natural do fluxo).
    """
    def __init__(self, id: str, nome: str, quantidade: float, unidade: str, tipo: str,
                 origem: Optional['Processo'] = None, destino: Optional['Processo'] = None):
        """
        Inicializa um novo Fluxo.

        Args:
            id (str): Identificador único para o fluxo.
            nome (str): Nome do fluxo.
            quantidade (float): A quantidade medida do fluxo.
            unidade (str): A unidade da quantidade.
            tipo (str): O tipo de fluxo (e.g., 'Energia', 'Material').
            origem (Optional[Processo]): O processo de origem (padrão é None).
            destino (Optional[Processo]): O processo de destino (padrão é None).
        """
        # Atributo: id (str) - Identificador único para referência ao fluxo.
        self.id: str = id
        # Atributo: nome (str) - Nome legível para identificação do fluxo.
        self.nome: str = nome
        # Atributo: origem (Optional[Processo]) - Referência ao objeto Processo de onde o fluxo sai. Pode ser None para fluxos de entrada do sistema.
        self.origem: Optional['Processo'] = origem
        # Atributo: destino (Optional[Processo]) - Referência ao objeto Processo para onde o fluxo entra. Pode ser None para fluxos de saída do sistema.
        self.destino: Optional['Processo'] = destino
        # Atributo: quantidade (float) - O valor numérico do fluxo em sua unidade natural (ex: 100 kWh, 50 kg).
        self.quantidade: float = quantidade
        # Atributo: unidade (str) - A unidade de medida da quantidade (ex: 'kWh', 'kg', 'horas').
        self.unidade: str = unidade
        # Atributo: tipo (str) - Classificação do fluxo (ex: 'Energia', 'Material', 'Serviço', 'Dinheiro').
        self.tipo: str = tipo
        # Atributo: emergia_calculada (Optional[float]) - Armazena o resultado do cálculo da emergia para este fluxo (em sej). Inicialmente None.
        self.emergia_calculada: Optional[float] = None
        # Atributo: transformidade_calculada (Optional[float]) - Armazena o resultado do cálculo da transformidade para este fluxo (em sej por unidade do fluxo). Inicialmente None.
        self.transformidade_calculada: Optional[float] = None
        # Atributo: uev_associado (Optional[float]) - Armazena o Valor Unitário de Emergia (UEV) utilizado para calcular a emergia deste fluxo (em sej por unidade do fluxo). Inicialmente None.
        self.uev_associado: Optional[float] = None


    # Método para associar o processo de origem a este fluxo.
    # Também adiciona este fluxo à lista de saídas do processo de origem.
    def associar_origem(self, processo: 'Processo'):
        """
        Associa um processo como origem deste fluxo.

        Args:
            processo (Processo): O processo de origem.
        """
        self.origem = processo
        # Garante que o fluxo seja adicionado às saídas do processo de origem.
        processo.adicionar_saida(self)


    # Método para associar o processo de destino a este fluxo.
    # Também adiciona este fluxo à lista de entradas do processo de destino.
    def associar_destino(self, processo: 'Processo'):
        """
        Associa um processo como destino deste fluxo.

        Args:
            processo (Processo): O processo de destino.
        """
        self.destino = processo
        # Garante que o fluxo seja adicionado às entradas do processo de destino.
        processo.adicionar_entrada(self)

    # Método para definir o valor da emergia calculada para este fluxo.
    def set_emergia(self, emergia: float):
        """
        Define o valor da emergia calculada para este fluxo.

        Args:
            emergia (float): O valor da emergia em sej.
        """
        # Atributo: emergia_calculada (float) - Define o valor calculado da emergia.
        self.emergia_calculada = emergia

    # Método para definir o valor da transformidade calculada para este fluxo.
    def set_transformidade(self, transformidade: float):
        """
        Define o valor da transformidade calculada para este fluxo.

        Args:
            transformidade (float): O valor da transformidade em sej/unidade.
        """
        # Atributo: transformidade_calculada (float) - Define o valor calculado da transformidade.
        self.transformidade_calculada = transformidade

    # Método para representação em string do objeto Fluxo.
    def __str__(self) -> str:
        """Retorna uma representação em string do Fluxo."""
        origem_id = self.origem.id if self.origem else "Sistema Exterior"
        destino_id = self.destino.id if self.destino else "Sistema Exterior"
        return f"Fluxo(id='{self.id}', nome='{self.nome}', de='{origem_id}', para='{destino_id}')"

    # Método para representação mais detalhada do objeto Fluxo (para debugging).
    def __repr__(self) -> str:
        """Retorna uma representação oficial do Fluxo."""
        origem_repr = repr(self.origem) if self.origem else "None"
        destino_repr = repr(self.destino) if self.destino else "None"
        return f"Fluxo(id='{self.id}', nome='{self.nome}', origem={origem_repr}, destino={destino_repr}, quantidade={self.quantidade}, unidade='{self.unidade}', tipo='{self.tipo}', emergia_calculada={self.emergia_calculada}, transformidade_calculada={self.transformidade_calculada}, uev_associado={self.uev_associado})"

    # Método para comparação de igualdade entre objetos Fluxo (baseado no ID).
    def __eq__(self, other) -> bool:
        """Compara dois objetos Fluxo com base em seu ID."""
        if not isinstance(other, Fluxo):
            return NotImplemented
        return self.id == other.id

    # Método para gerar um hash do objeto Fluxo (baseado no ID) para uso em sets ou dicionários.
    def __hash__(self) -> int:
        """Retorna o hash do objeto Fluxo com base em seu ID."""
        return hash(self.id)