from typing import List, Optional
from .processo import Processo
from .fluxo import Fluxo

# Classe que representa a rede de processos e fluxos de um sistema em análise emergética.
# Funciona como um contêiner para os objetos Processo e Fluxo, gerenciando suas conexões.
class RedeProcessos:
    """
    Representa a rede de processos e fluxos que compõem o sistema em análise.

    Atributos:
        lista_processos (List[Processo]): Lista de todos os processos na rede.
        lista_fluxos (List[Fluxo]): Lista de todos os fluxos na rede.
    """
    def __init__(self):
        """
        Inicializa uma nova RedeProcessos vazia.
        """
        # Atributo: lista_processos (List[Processo]) - Armazena todos os objetos Processo que fazem parte desta rede.
        self.lista_processos: List[Processo] = []
        # Atributo: lista_fluxos (List[Fluxo]) - Armazena todos os objetos Fluxo que conectam os processos ou interagem com o exterior.
        self.lista_fluxos: List[Fluxo] = []

    # Método para adicionar um objeto Processo à rede.
    # Garante que não haja processos duplicados (baseado no ID do processo).
    def adicionar_processo(self, processo: Processo):
        """
        Adiciona um processo à rede.

        Args:
            processo (Processo): O objeto Processo a ser adicionado.
        """
        # Verifica se um processo com o mesmo ID já existe na lista.
        if not any(p.id == processo.id for p in self.lista_processos):
            self.lista_processos.append(processo)
            # print(f"Processo '{processo.nome}' (ID: {processo.id}) adicionado à rede.")
        # else:
            # print(f"Aviso: Processo com ID '{processo.id}' já existe na rede. Ignorando adição.")

    # Método para remover um objeto Processo da rede.
    # Nota: A remoção de um processo pode invalidar fluxos conectados a ele.
    # Uma lógica mais robusta consideraria a remoção ou tratamento desses fluxos.
    def remover_processo(self, processo: Processo):
        """
        Remove um processo da rede.

        Args:
            processo (Processo): O objeto Processo a ser removido.
        """
        # Remove o processo se ele existir na lista.
        if processo in self.lista_processos:
            self.lista_processos.remove(processo)
            # print(f"Processo '{processo.nome}' (ID: {processo.id}) removido da rede.")
            # Lógica adicional poderia ser implementada aqui para remover fluxos conectados
            # ou marcar fluxos como inválidos.
        # else:
            # print(f"Aviso: Processo '{processo.nome}' (ID: {processo.id}) não encontrado na rede para remoção.")


    # Método para adicionar um objeto Fluxo à rede.
    # Garante que não haja fluxos duplicados (baseado no ID do fluxo).
    # Uma validação adicional poderia verificar se origem/destino (se não forem None)
    # existem na lista de processos antes de adicionar o fluxo.
    def adicionar_fluxo(self, fluxo: Fluxo):
        """
        Adiciona um fluxo à rede.

        Args:
            fluxo (Fluxo): O objeto Fluxo a ser adicionado.
        """
        # Verifica se um fluxo com o mesmo ID já existe na lista.
        if not any(f.id == fluxo.id for f in self.lista_fluxos):
            self.lista_fluxos.append(fluxo)
            # print(f"Fluxo '{fluxo.nome}' (ID: {fluxo.id}) adicionado à rede.")
        # else:
            # print(f"Aviso: Fluxo com ID '{fluxo.id}' já existe na rede. Ignorando adição.")

    # Método para remover um objeto Fluxo da rede.
    def remover_fluxo(self, fluxo: Fluxo):
        """
        Remove um fluxo da rede.

        Args:
            fluxo (Fluxo): O objeto Fluxo a ser removido.
        """
        # Remove o fluxo se ele existir na lista.
        if fluxo in self.lista_fluxos:
            self.lista_fluxos.remove(fluxo)
            # print(f"Fluxo '{fluxo.nome}' (ID: {fluxo.id}) removido da rede.")
        # else:
            # print(f"Aviso: Fluxo '{fluxo.nome}' (ID: {fluxo.id}) não encontrado na rede para remoção.")

    # Método para buscar um Processo na rede pelo seu identificador único.
    def get_processo_por_id(self, id: str) -> Optional[Processo]:
        """
        Busca um processo na rede pelo seu ID.

        Args:
            id (str): O ID do processo a ser buscado.

        Returns:
            Optional[Processo]: O objeto Processo encontrado, ou None se não existir.
        """
        # Itera sobre a lista de processos procurando por um ID correspondente.
        for processo in self.lista_processos:
            if processo.id == id:
                return processo
        # Retorna None se nenhum processo com o ID especificado for encontrado.
        return None

    # Método para buscar um Fluxo na rede pelo seu identificador único.
    def get_fluxo_por_id(self, id: str) -> Optional[Fluxo]:
        """
        Busca um fluxo na rede pelo seu ID.

        Args:
            id (str): O ID do fluxo a ser buscado.

        Returns:
            Optional[Fluxo]: O objeto Fluxo encontrado, ou None se não existir.
        """
        # Itera sobre a lista de fluxos procurando por um ID correspondente.
        for fluxo in self.lista_fluxos:
            if fluxo.id == id:
                return fluxo
        # Retorna None se nenhum fluxo com o ID especificado for encontrado.
        return None

    # Método para validar a conectividade básica da rede.
    # Verifica se todos os fluxos que possuem origem ou destino definidos
    # estão conectados a processos que existem na lista de processos da rede.
    def validar_conectividade(self) -> bool:
        """
        Verifica se a rede de processos e fluxos está conectivamente válida.
        Uma rede é considerada válida se:
        - Cada fluxo com origem definida está conectado a um processo que existe na rede.
        - Cada fluxo com destino definido está conectado a um processo que existe na rede.

        Retorna:
            bool: True se a conectividade for válida, False caso contrário.
        """
        # Cria um conjunto de IDs de processos para busca rápida.
        processo_ids = {p.id for p in self.lista_processos}

        # Itera sobre cada fluxo na rede.
        for fluxo in self.lista_fluxos:
            # Verifica se a origem do fluxo está na rede (se a origem não for None).
            if fluxo.origem is not None:
                if fluxo.origem.id not in processo_ids:
                    print(f"Erro de conectividade: Origem do fluxo '{fluxo.id}' (Processo ID: {fluxo.origem.id}) não encontrada na rede.")
                    return False # Conectividade inválida se a origem não estiver na rede

            # Verifica se o destino do fluxo está na rede (se o destino não for None).
            if fluxo.destino is not None:
                if fluxo.destino.id not in processo_ids:
                    print(f"Erro de conectividade: Destino do fluxo '{fluxo.id}' (Processo ID: {fluxo.destino.id}) não encontrado na rede.")
                    return False # Conectividade inválida se o destino não estiver na rede

        # Se todos os fluxos verificados estiverem conectados a processos existentes, a conectividade é válida.
        return True