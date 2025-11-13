import os
import json
from typing import Optional, Dict, Any
from .rede_processos import RedeProcessos
from .parametros import ParametrosCalculo
from .resultado import ResultadoAnalise

# Classe principal que representa um Projeto de Análise Emergética.
# Agrega os outros componentes da análise (Rede de Processos, Parâmetros, Resultados).
# Gerencia o ciclo de vida do projeto (criar, abrir, salvar, fechar).
class ProjetoAnalise:
    """
    Representa um projeto completo de análise emergética, agregando a rede de processos,
    os parâmetros de cálculo e os resultados. Gerencia o ciclo de vida do projeto.

    Atributos:
        nome (str): O nome do projeto.
        descricao (str): Uma descrição do projeto.
        caminho_arquivo (Optional[str]): O caminho completo para o arquivo onde o projeto está salvo.
        rede_processos (Optional[RedeProcessos]): O objeto RedeProcessos associado a este projeto.
        parametros_calculo (Optional[ParametrosCalculo]): O objeto ParametrosCalculo associado a este projeto.
        resultado (Optional[ResultadoAnalise]): O objeto ResultadoAnalise gerado por este projeto.
        status (str): O status atual do projeto (e.g., 'Novo', 'Carregado', 'Rede Associada', 'Resultados Calculados', 'Salvo', 'Fechado').
    """
    def __init__(self, nome: str, descricao: str):
        """
        Inicializa um novo Projeto de Análise Emergética.

        Args:
            nome (str): O nome do projeto.
            descricao (str): A descrição do projeto.
        """
        # Atributo: nome (str) - Nome identificador do projeto.
        self.nome: str = nome
        # Atributo: descricao (str) - Descrição detalhada sobre o escopo ou objetivo do projeto.
        self.descricao: str = descricao
        # Atributo: caminho_arquivo (Optional[str]) - Caminho no sistema de arquivos onde o projeto pode ser salvo/carregado. Inicialmente None.
        self.caminho_arquivo: Optional[str] = None
        # Atributo: rede_processos (Optional[RedeProcessos]) - Referência ao objeto que modela a rede do sistema. Inicialmente None.
        self.rede_processos: Optional[RedeProcessos] = None
        # Atributo: parametros_calculo (Optional[ParametrosCalculo]) - Referência ao objeto que contém os parâmetros de cálculo. Inicialmente None.
        self.parametros_calculo: Optional[ParametrosCalculo] = None
        # Atributo: resultado (Optional[ResultadoAnalise]) - Referência ao objeto que armazena os resultados da análise. Inicialmente None.
        self.resultado: Optional[ResultadoAnalise] = None
        # Atributo: status (str) - Indica o estado atual do projeto. Começa como 'Novo'.
        self.status: str = "Novo"


    # Método de classe para criar um novo projeto.
    @classmethod
    def criar_novo(cls, nome: str, descricao: str) -> 'ProjetoAnalise':
        """
        Cria e retorna uma nova instância de ProjetoAnalise.

        Args:
            nome (str): O nome para o novo projeto.
            descricao (str): A descrição para o novo projeto.

        Returns:
            ProjetoAnalise: Uma nova instância de ProjetoAnalise.
        """
        # Chama o construtor da classe para criar uma nova instância.
        print(f"Criando novo projeto: {nome}")
        return cls(nome, descricao)

    # Método de classe para abrir um projeto existente a partir de um arquivo.
    # Implementa a lógica de desserialização.
    @classmethod
    def abrir(cls, caminho: str) -> 'ProjetoAnalise':
        """
        Carrega um projeto de análise emergética a partir de um arquivo.

        Args:
            caminho (str): O caminho completo para o arquivo do projeto (.ei).

        Returns:
            ProjetoAnalise: A instância do projeto carregado.

        Raises:
            FileNotFoundError: Se o arquivo não for encontrado.
            json.JSONDecodeError: Se houver um erro na leitura do formato JSON.
            Exception: Para outros erros durante o carregamento.
        """
        print(f"Tentando abrir projeto de: {caminho}")
        try:
            # Abre o arquivo no modo leitura com codificação UTF-8.
            with open(caminho, 'r', encoding='utf-8') as f:
                # Carrega os dados do arquivo JSON para um dicionário Python.
                projeto_data = json.load(f)

            # Cria uma nova instância do projeto e preenche seus atributos com os dados carregados.
            # Assume que as classes associadas (RedeProcessos, ParametrosCalculo, ResultadoAnalise)
            # possuem um método de classe 'from_dict' para desserialização.
            nome = projeto_data.get('nome', 'Projeto sem nome')
            descricao = projeto_data.get('descricao', 'Sem descrição')
            projeto = cls(nome, descricao)
            projeto.caminho_arquivo = caminho
            projeto.status = projeto_data.get('status', 'Carregado (Status Desconhecido)') # Mantém o status salvo ou define um padrão

            # Desserializa os objetos associados se os dados existirem.
            if 'rede_processos' in projeto_data and projeto_data['rede_processos'] is not None:
                 # Chama o método from_dict da classe RedeProcessos.
                projeto.rede_processos = RedeProcessos.from_dict(projeto_data['rede_processos'])
            if 'parametros_calculo' in projeto_data and projeto_data['parametros_calculo'] is not None:
                # Chama o método from_dict da classe ParametrosCalculo.
                projeto.parametros_calculo = ParametrosCalculo.from_dict(projeto_data['parametros_calculo'])
            if 'resultado' in projeto_data and projeto_data['resultado'] is not None:
                 # Chama o método from_dict da classe ResultadoAnalise.
                projeto.resultado = ResultadoAnalise.from_dict(projeto_data['resultado'])

            projeto.status = "Carregado" # Atualiza o status para 'Carregado' após sucesso
            print(f"Projeto '{nome}' carregado com sucesso.")
            return projeto

        except FileNotFoundError:
            print(f"Erro: Arquivo não encontrado em {caminho}")
            raise # Reressalta a exceção para ser tratada pela InterfaceUsuario
        except json.JSONDecodeError:
            print(f"Erro: Falha ao decodificar o arquivo JSON em {caminho}. O arquivo pode estar corrompido.")
            raise # Reressalta a exceção
        except Exception as e:
            print(f"Erro inesperado ao abrir o projeto de {caminho}: {e}")
            raise # Reressalta a exceção


    # Método para salvar o estado atual do projeto em um arquivo.
    # Implementa a lógica de serialização.
    def salvar(self):
        """
        Salva o estado atual do projeto no arquivo especificado por caminho_arquivo.
        Se caminho_arquivo não estiver definido, levanta um ValueError.
        """
        # Verifica se o caminho do arquivo foi definido.
        if not self.caminho_arquivo:
            print("Erro: Caminho do arquivo não definido para salvar o projeto.")
            raise ValueError("Caminho do arquivo não definido")

        print(f"Salvando projeto em: {self.caminho_arquivo}")
        try:
            # Cria o diretório se ele não existir.
            diretorio = os.path.dirname(self.caminho_arquivo)
            if diretorio and not os.path.exists(diretorio):
                os.makedirs(diretorio)
                print(f"Diretório '{diretorio}' criado.")

            # Prepara os dados do projeto para serialização.
            # Assume que as classes associadas possuem um método 'to_dict' para serialização.
            projeto_data = self.to_dict()

            # Abre o arquivo no modo escrita com codificação UTF-8.
            with open(self.caminho_arquivo, 'w', encoding='utf-8') as f:
                # Escreve os dados serializados no arquivo no formato JSON indentado.
                json.dump(projeto_data, f, indent=4)

            self.status = "Salvo" # Atualiza o status para 'Salvo' após sucesso
            print("Projeto salvo com sucesso.")

        except Exception as e:
            print(f"Erro ao salvar o projeto em {self.caminho_arquivo}: {e}")
            # O status pode ser mantido ou alterado para um estado de erro de salvamento
            # self.status = "Erro ao Salvar" # Opcional: definir um status de erro
            raise # Reressalta a exceção para tratamento posterior se necessário


    # Método para fechar o projeto atual.
    # Limpa as referências aos componentes da análise e reseta o caminho do arquivo.
    def fechar(self):
        """
        Fecha o projeto atual, liberando referências e resetando o estado.
        """
        print(f"Fechando projeto: {self.nome}")
        # Reseta os atributos para o estado inicial ou None.
        self.caminho_arquivo = None
        self.rede_processos = None
        self.parametros_calculo = None
        self.resultado = None
        self.status = "Fechado" # Define o status como 'Fechado'
        print("Projeto fechado.")

    # Método para associar um objeto RedeProcessos ao projeto.
    def associar_rede(self, rede: RedeProcessos):
        """
        Associa um objeto RedeProcessos a este projeto.

        Args:
            rede (RedeProcessos): O objeto RedeProcessos a ser associado.
        """
        # Atributo: rede_processos (RedeProcessos) - Define a referência ao objeto RedeProcessos.
        self.rede_processos = rede
        self.status = "Rede Associada" # Atualiza o status

    # Método para associar um objeto ParametrosCalculo ao projeto.
    def associar_parametros(self, params: ParametrosCalculo):
        """
        Associa um objeto ParametrosCalculo a este projeto.

        Args:
            params (ParametrosCalculo): O objeto ParametrosCalculo a ser associado.
        """
        # Atributo: parametros_calculo (ParametrosCalculo) - Define a referência ao objeto ParametrosCalculo.
        self.parametros_calculo = params
        # O status pode ser atualizado se a definição de parâmetros for um marco importante.
        # Ex: self.status = "Parâmetros Definidos"

    # Método para associar um objeto ResultadoAnalise ao projeto.
    def associar_resultados(self, resultado: ResultadoAnalise):
        """
        Associa um objeto ResultadoAnalise a este projeto.

        Args:
            resultado (ResultadoAnalise): O objeto ResultadoAnalise a ser associado.
        """
        # Atributo: resultado (ResultadoAnalise) - Define a referência ao objeto ResultadoAnalise.
        self.resultado = resultado
        self.status = "Resultados Calculados" # Atualiza o status

    # Método para serializar o objeto ProjetoAnalise e seus componentes associados para um dicionário.
    # Este dicionário pode ser facilmente serializado para JSON.
    def to_dict(self) -> Dict[str, Any]:
        """
        Serializa o objeto ProjetoAnalise e seus componentes associados para um dicionário.

        Returns:
            Dict[str, Any]: Um dicionário representando o estado do projeto.
        """
        # Cria um dicionário com os atributos básicos do projeto.
        project_dict = {
            'nome': self.nome,
            'descricao': self.descricao,
            'status': self.status, # Salva o status atual
            'rede_processos': None, # Inicializa como None
            'parametros_calculo': None, # Inicializa como None
            'resultado': None # Inicializa como None
        }

        # Serializa os objetos associados se eles existirem, chamando seus respectivos métodos to_dict.
        if self.rede_processos:
            project_dict['rede_processos'] = self.rede_processos.to_dict() # Assume que RedeProcessos tem to_dict()
        if self.parametros_calculo:
            project_dict['parametros_calculo'] = self.parametros_calculo.to_dict() # Assume que ParametrosCalculo tem to_dict()
        if self.resultado:
            project_dict['resultado'] = self.resultado.to_dict() # Assume que ResultadoAnalise tem to_dict()

        # Retorna o dicionário completo.
        return project_dict

    # Método de classe para desserializar um dicionário (geralmente vindo de JSON) de volta para um objeto ProjetoAnalise.
    # Este método complementa o método to_dict.
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProjetoAnalise':
        """
        Desserializa um dicionário para criar um objeto ProjetoAnalise e seus componentes associados.

        Args:
            data (Dict[str, Any]): O dicionário contendo os dados do projeto.

        Returns:
            ProjetoAnalise: Uma nova instância de ProjetoAnalise populada com os dados do dicionário.
        """
        # Cria uma nova instância do projeto com os dados básicos do dicionário.
        nome = data.get('nome', 'Projeto Deserializado')
        descricao = data.get('descricao', 'Sem descrição deserializada')
        projeto = cls(nome, descricao)
        projeto.status = data.get('status', 'Deserializado') # Carrega o status salvo

        # Desserializa os objetos associados chamando seus respectivos métodos from_dict, se os dados existirem.
        # Usa .get() para lidar com chaves ausentes no dicionário.
        rede_data = data.get('rede_processos')
        if rede_data is not None:
            # Chama o método from_dict da classe RedeProcessos.
            projeto.rede_processos = RedeProcessos.from_dict(rede_data) # Assume que RedeProcessos tem from_dict()

        parametros_data = data.get('parametros_calculo')
        if parametros_data is not None:
            # Chama o método from_dict da classe ParametrosCalculo.
            projeto.parametros_calculo = ParametrosCalculo.from_dict(parametros_data) # Assume que ParametrosCalculo tem from_dict()

        resultado_data = data.get('resultado')
        if resultado_data is not None:
            # Chama o método from_dict da classe ResultadoAnalise.
            projeto.resultado = ResultadoAnalise.from_dict(resultado_data) # Assume que ResultadoAnalise tem from_dict()

        # Retorna a instância do projeto populada.
        return projeto

# Adicionando métodos to_dict e from_dict às classes do modelo para serialização/desserialização

# Em processo.py
class Processo:
    # ... (métodos existentes) ...
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'nome': self.nome,
            'descricao': self.descricao,
            # Não serializamos as listas de entradas/saídas aqui para evitar ciclos e complexidade.
            # A rede deve ser reconstruída a partir da lista de fluxos.
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Processo':
        return cls(id=data['id'], nome=data['nome'], descricao=data.get('descricao', ''))

# Em fluxo.py
class Fluxo:
    # ... (métodos existentes) ...
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'nome': self.nome,
            # Salva apenas os IDs da origem e destino. O objeto Processo será associado na desserialização da RedeProcessos.
            'origem_id': self.origem.id if self.origem else None,
            'destino_id': self.destino.id if self.destino else None,
            'quantidade': self.quantidade,
            'unidade': self.unidade,
            'tipo': self.tipo,
            'emergia_calculada': self.emergia_calculada,
            'transformidade_calculada': self.transformidade_calculada,
            'uev_associado': self.uev_associado
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], processos_por_id: Dict[str, Processo]) -> 'Fluxo':
        # Na desserialização do Fluxo, precisamos de um mapa de IDs de processos para objetos Processo.
        # Este mapa será fornecido pelo método from_dict da RedeProcessos.
        origem = processos_por_id.get(data['origem_id']) if data.get('origem_id') else None
        destino = processos_por_id.get(data['destino_id']) if data.get('destino_id') else None

        fluxo = cls(
            id=data['id'],
            nome=data['nome'],
            origem=origem,
            destino=destino,
            quantidade=data['quantidade'],
            unidade=data['unidade'],
            tipo=data['tipo']
        )
        fluxo.emergia_calculada = data.get('emergia_calculada')
        fluxo.transformidade_calculada = data.get('transformidade_calculada')
        fluxo.uev_associado = data.get('uev_associado')

        # Garante que os fluxos sejam adicionados às listas de entradas/saídas dos processos
        if origem:
            origem.adicionar_saida(fluxo)
        if destino:
            destino.adicionar_entrada(fluxo)

        return fluxo

# Em rede_processos.py
class RedeProcessos:
    # ... (métodos existentes) ...
    def to_dict(self) -> Dict[str, Any]:
        return {
            'processos': [p.to_dict() for p in self.lista_processos], # Assume que Processo tem to_dict()
            'fluxos': [f.to_dict() for f in self.lista_fluxos] # Assume que Fluxo tem to_dict()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RedeProcessos':
        rede = cls()
        processos_data = data.get('processos', [])
        fluxos_data = data.get('fluxos', [])

        # Primeiro, cria todos os objetos Processo e armazena em um dicionário para busca rápida
        processos_por_id: Dict[str, Processo] = {}
        for p_data in processos_data:
            processo = Processo.from_dict(p_data) # Assume que Processo tem from_dict()
            rede.adicionar_processo(processo)
            processos_por_id[processo.id] = processo

        # Em seguida, cria os objetos Fluxo, associando origem e destino usando o dicionário de processos
        for f_data in fluxos_data:
            # Passa o dicionário de processos para o from_dict do Fluxo
            fluxo = Fluxo.from_dict(f_data, processos_por_id) # Assume que Fluxo tem from_dict()
            rede.adicionar_fluxo(fluxo)

        return rede

# Em parametros.py
class ParametrosCalculo:
    # ... (métodos existentes) ...
    def to_dict(self) -> Dict[str, Any]:
        return {
            'fronteira_sistema': self.fronteira_sistema,
            'base_uevs': self.base_uevs, # Dicionário é serializável diretamente
            'indices_selecionados': self.indices_selecionados # Lista é serializável diretamente
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ParametrosCalculo':
        params = cls()
        params.set_fronteira(data.get('fronteira_sistema'))
        params.base_uevs = data.get('base_uevs', {})
        params.indices_selecionados = data.get('indices_selecionados', [])
        return params

# Em resultado.py
class ResultadoAnalise:
    # ... (métodos existentes) ...
    def to_dict(self) -> Dict[str, Any]:
        # A serialização de tabelas (DataFrames) e diagramas requer tratamento específico.
        # Para DataFrames, usar to_dict() do pandas é uma opção.
        # Para diagramas, salvar em arquivo e serializar o caminho pode ser necessário.
        # Aqui, faremos uma serialização simples, assumindo que as tabelas
        # podem ser convertidas para listas de dicionários e o diagrama é um caminho/string.
        tabela_fluxos_serializada = None
        if self.tabela_fluxos_emergia:
             # Assumindo que tabela_fluxos_emergia tem um método to_dict() ou é serializável
             if hasattr(self.tabela_fluxos_emergia, 'to_dict'):
                 tabela_fluxos_serializada = self.tabela_fluxos_emergia.to_dict() # Ex: pandas df.to_dict('records')
             else:
                 # Fallback ou tratamento de outros tipos
                 tabela_fluxos_serializada = str(self.tabela_fluxos_emergia) # Simplificado para teste

        tabela_indices_serializada = None
        if self.tabela_indices:
             # Assumindo que tabela_indices tem um método to_dict() ou é serializável
             if hasattr(self.tabela_indices, 'to_dict'):
                 tabela_indices_serializada = self.tabela_indices.to_dict() # Ex: pandas df.to_dict('records')
             else:
                 # Fallback ou tratamento de outros tipos
                 tabela_indices_serializada = str(self.tabela_indices) # Simplificado para teste

        return {
            'emergia_total_sistema': self.emergia_total_sistema,
            'tabela_fluxos_emergia': tabela_fluxos_serializada,
            'tabela_indices': tabela_indices_serializada,
            'diagrama_emergia': self.diagrama_emergia # Assumindo que é serializável (string, path)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ResultadoAnalise':
        # A desserialização de tabelas e diagramas também requer tratamento específico.
        # Se eram DataFrames, precisaríamos de pd.DataFrame.from_dict().
        # Aqui, faremos o inverso da serialização simples.
        emergia_total = data.get('emergia_total_sistema', 0.0)
        tabela_fluxos_data = data.get('tabela_fluxos_emergia')
        tabela_indices_data = data.get('tabela_indices')
        diagrama_data = data.get('diagrama_emergia')

        # Exemplo de como desserializar se fossem listas de dicionários (simulando pandas df.to_dict('records'))
        # tabela_fluxos = pd.DataFrame.from_dict(tabela_fluxos_data) if isinstance(tabela_fluxos_data, list) else None
        # tabela_indices = pd.DataFrame.from_dict(tabela_indices_data) if isinstance(tabela_indices_data, list) else None
        # Para o teste, apenas repassamos os dados brutos ou desserializamos o que foi serializado (strings)
        tabela_fluxos = tabela_fluxos_data # Manter como está para o mock no teste
        tabela_indices = tabela_indices_data # Manter como está para o mock no teste


        return cls(
            emergia_total_sistema=emergia_total,
            tabela_fluxos_emergia=tabela_fluxos,
            tabela_indices=tabela_indices,
            diagrama_emergia=diagrama_data
        )