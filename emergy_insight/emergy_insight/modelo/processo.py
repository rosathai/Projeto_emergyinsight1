from typing import List, TYPE_CHECKING

# Importação condicional para evitar dependência circular durante a verificação de tipos.
# Fluxo importa Processo, Processo importa Fluxo. TYPE_CHECKING resolve isso.
if TYPE_CHECKING:
    from .fluxo import Fluxo

# Classe que representa um Processo dentro de uma rede emergética.
# Um processo é uma atividade ou transformação que consome entradas e produz saídas.
class Processo:
    """
    Representa um processo dentro de uma rede de análise emergética.

    Atributos:
        id (str): Identificador único do processo.
        nome (str): Nome descritivo do processo.
        descricao (str): Breve descrição do processo.
        entradas (List[Fluxo]): Lista de fluxos que entram neste processo.
        saidas (List[Fluxo]): Lista de fluxos que saem deste processo.
    """
    def __init__(self, id: str, nome: str, descricao: str = ""):
        """
        Inicializa um novo Processo.

        Args:
            id (str): Identificador único para o processo.
            nome (str): Nome do processo.
            descricao (str): Descrição opcional do processo (padrão é "").
        """
        # Atributo: id (str) - Identificador único para referência ao processo.
        self.id: str = id
        # Atributo: nome (str) - Nome legível para identificação do processo.
        self.nome: str = nome
        # Atributo: descricao (str) - Campo opcional para detalhes adicionais sobre o processo.
        self.descricao: str = descricao
        # Atributo: entradas (List[Fluxo]) - Lista para armazenar os objetos Fluxo que chegam a este processo.
        self.entradas: List['Fluxo'] = []
        # Atributo: saidas (List[Fluxo]) - Lista para armazenar os objetos Fluxo que partem deste processo.
        self.saidas: List['Fluxo'] = []

    # Método para adicionar um fluxo à lista de entradas do processo.
    # Estabelece a conexão de um fluxo *para* este processo.
    def adicionar_entrada(self, fluxo: 'Fluxo'):
        """
        Adiciona um fluxo à lista de entradas do processo.

        Args:
            fluxo (Fluxo): O objeto Fluxo a ser adicionado como entrada.
        """
        # Verifica se o fluxo já está na lista para evitar duplicatas.
        if fluxo not in self.entradas:
            self.entradas.append(fluxo)
            # Opcional: garantir que a origem do fluxo esteja associada (embora a lógica de associação seja do Fluxo).
            # if fluxo.destino is None or fluxo.destino != self:
            #     fluxo.associar_destino(self) # Esta associação deve ser feita ao criar/gerenciar o Fluxo

    # Método para adicionar um fluxo à lista de saídas do processo.
    # Estabelece a conexão de um fluxo *a partir* deste processo.
    def adicionar_saida(self, fluxo: 'Fluxo'):
        """
        Adiciona um fluxo à lista de saídas do processo.

        Args:
            fluxo (Fluxo): O objeto Fluxo a ser adicionado como saída.
        """
        # Verifica se o fluxo já está na lista para evitar duplicatas.
        if fluxo not in self.saidas:
            self.saidas.append(fluxo)
            # Opcional: garantir que o destino do fluxo esteja associado (embora a lógica de associação seja do Fluxo).
            # if fluxo.origem is None or fluxo.origem != self:
            #     fluxo.associar_origem(self) # Esta associação deve ser feita ao criar/gerenciar o Fluxo

    # Método para representação em string do objeto Processo.
    def __str__(self) -> str:
        """Retorna uma representação em string do Processo."""
        return f"Processo(id='{self.id}', nome='{self.nome}')"

    # Método para representação mais detalhada do objeto Processo (para debugging).
    def __repr__(self) -> str:
        """Retorna uma representação oficial do Processo."""
        return f"Processo(id='{self.id}', nome='{self.nome}', descricao='{self.descricao}', entradas={len(self.entradas)}, saidas={len(self.saidas)})"

    # Método para comparação de igualdade entre objetos Processo (baseado no ID).
    def __eq__(self, other) -> bool:
        """Compara dois objetos Processo com base em seu ID."""
        if not isinstance(other, Processo):
            return NotImplemented
        return self.id == other.id

    # Método para gerar um hash do objeto Processo (baseado no ID) para uso em sets ou dicionários.
    def __hash__(self) -> int:
        """Retorna o hash do objeto Processo com base em seu ID."""
        return hash(self.id)