import csv
import os
from typing import List, Dict, Any, Optional
# Importa as classes do modelo que esta classe irá manipular
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# Classe responsável por importar dados de Inventário do Ciclo de Vida (LCI).
# Atualmente suporta importação a partir de arquivos CSV.
# Em versões futuras, poderia suportar outros formatos (ex: Ecoinvent, bancos de dados).
# Esta classe atua como parte da camada de "Dados" ou "Acesso a Dados" no padrão MVC conceitual.
class BaseDadosLCI:
    """
    Gerencia a importação de dados de Inventário do Ciclo de Vida (LCI) para popular
    uma RedeProcessos. Atualmente suporta o formato CSV.

    Atributos:
        tipo (str): O tipo da fonte de dados LCI (e.g., 'CSV', 'Ecoinvent', 'BancoDados').
        conexao_info (str): Informações de conexão/localização da fonte de dados (ex: caminho do arquivo para CSV).
        _conectado (bool): Atributo interno para rastrear o estado da conexão.
    """
    def __init__(self, tipo: str, conexao_info: str):
        """
        Inicializa uma nova instância de BaseDadosLCI.

        Args:
            tipo (str): O tipo da fonte de dados (ex: 'CSV').
            conexao_info (str): O caminho do arquivo ou string de conexão.
        """
        # Atributo: tipo (str) - Especifica o formato ou tipo da fonte de dados LCI.
        self.tipo: str = tipo
        # Atributo: conexao_info (str) - Contém os detalhes necessários para acessar a fonte de dados (ex: caminho do arquivo CSV).
        self.conexao_info: str = conexao_info
        # Atributo interno: _conectado (bool) - Flag que indica se a conexão com a fonte de dados está ativa. Inicialmente False.
        self._conectado: bool = False

    # Método conceitual para estabelecer uma conexão com a fonte de dados.
    # Para CSV, pode ser apenas uma verificação de existência do arquivo.
    def conectar(self) -> bool:
        """
        Estabelece uma conexão com a fonte de dados LCI.
        Para tipo 'CSV', verifica a existência do arquivo.

        Retorna:
            bool: True se a conexão for bem-sucedida, False caso contrário.
        """
        print(f"Tentando conectar à fonte de dados LCI ({self.tipo}): {self.conexao_info}")
        if self.tipo == 'CSV':
            # Para CSV, a "conexão" é simplesmente verificar se o arquivo existe.
            if os.path.exists(self.conexao_info):
                self._conectado = True
                print("Conexão CSV bem-sucedida.")
                return True
            else:
                print(f"Erro de conexão: Arquivo CSV não encontrado em {self.conexao_info}")
                self._conectado = False
                return False
        # Adicionar lógica para outros tipos de conexão aqui (ex: banco de dados)
        else:
            print(f"Tipo de fonte de dados LCI '{self.tipo}' não suportado para conexão.")
            self._conectado = False
            return False

    # Método para validar o formato da fonte de dados LCI.
    # Para CSV, verifica se as colunas esperadas estão presentes.
    def validar_formato(self) -> bool:
        """
        Valida o formato da fonte de dados LCI.
        Para tipo 'CSV', verifica a presença das colunas esperadas no cabeçalho.

        Retorna:
            bool: True se o formato for válido, False caso contrário.
        """
        print(f"Validando formato da fonte de dados LCI ({self.tipo})...")
        # Não é estritamente necessário estar conectado para validar o formato do arquivo,
        # mas garante que o arquivo exista antes de tentar ler.
        if not self._conectado:
            # Tenta conectar antes de validar se ainda não está conectado
            if not self.conectar():
                 print("Erro de validação: Não conectado à fonte de dados e a tentativa de conectar falhou.")
                 return False


        if self.tipo == 'CSV':
            try:
                # Abre o arquivo e lê o cabeçalho para verificar as colunas.
                with open(self.conexao_info, 'r', newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    # Lê a primeira linha (cabeçalho).
                    try:
                         header = next(reader)
                    except StopIteration:
                         # Arquivo vazio, cabeçalho não encontrado
                         print(f"Erro de validação de formato CSV: Arquivo vazio ou sem cabeçalho em {self.conexao_info}")
                         return False

                    # Define as colunas esperadas para o formato CSV.
                    expected_columns = [
                        "ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino",
                        "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"
                    ]
                    # Compara as colunas lidas com as colunas esperadas.
                    if header == expected_columns:
                        print("Formato CSV validado com sucesso.")
                        return True
                    else:
                        print(f"Erro de validação de formato CSV: Colunas esperadas {expected_columns}, encontradas {header}")
                        return False
            except FileNotFoundError:
                # Este caso deveria ser pego pela conexão, mas é uma salvaguarda.
                print(f"Erro de validação: Arquivo não encontrado em {self.conexao_info}")
                return False
            except Exception as e:
                print(f"Erro inesperado ao validar formato CSV: {e}")
                return False
        # Adicionar lógica de validação para outros tipos aqui
        else:
            print(f"Tipo de fonte de dados LCI '{self.tipo}' não suportado para validação de formato.")
            return False


    # Método principal para importar os dados LCI e popular a RedeProcessos.
    # Para CSV, lê cada linha e cria objetos Processo e Fluxo.
    def importar_para_rede(self, rede_processos: RedeProcessos) -> bool:
        """
        Importa os dados LCI da fonte configurada e popula a RedeProcessos fornecida.

        Args:
            rede_processos (RedeProcessos): A instância de RedeProcessos a ser populada.
            Esta instância será modificada por este método.

        Retorna:
            bool: True se a importação for bem-sucedida, False caso contrário.
        """
        print(f"Iniciando importação de dados LCI ({self.tipo})...")
        # Tenta conectar e validar o formato antes de importar.
        # Se validar_formato retornar False, ele já terá tentado conectar internamente.
        if not self.validar_formato():
            print("Importação cancelada devido a erro de formato ou conexão inicial.")
            return False

        # Limpa a rede existente antes de popular com novos dados, para garantir um estado limpo.
        # Isso é importante se a importação for chamada em uma rede já populada.
        rede_processos.lista_processos.clear()
        rede_processos.lista_fluxos.clear()
        processos_criados: Dict[str, Processo] = {} # Dicionário temporário para rastrear processos durante a importação

        if self.tipo == 'CSV':
            try:
                with open(self.conexao_info, 'r', newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    next(reader) # Pula o cabeçalho

                    # Itera sobre cada linha do arquivo CSV (exceto o cabeçalho).
                    for row in reader:
                        # Pula linhas vazias ou com número incorreto de colunas para evitar IndexError.
                        if len(row) != 9:
                             if any(row): # Se a linha não for completamente vazia, imprime um aviso
                                print(f"Aviso: Pulando linha malformada com {len(row)} colunas: {row}")
                             continue # Pula para a próxima linha

                        # Extrai os dados da linha.
                        # Remove espaços em branco extras no início/fim de cada campo.
                        try:
                            id_origem_str = row[0].strip()
                            nome_origem = row[1].strip()
                            id_destino_str = row[2].strip()
                            nome_destino = row[3].strip()
                            id_fluxo = row[4].strip()
                            nome_fluxo = row[5].strip()
                            quantidade_str = row[6].strip()
                            unidade = row[7].strip()
                            tipo_fluxo = row[8].strip()
                        except IndexError:
                             # Se por algum motivo a linha tiver menos de 9 colunas apesar da verificação inicial,
                             # ou se o strip() falhar de forma inesperada, captura o erro.
                             print(f"Erro ao processar linha: Falha ao extrair dados. Pulando linha: {row}")
                             continue


                        # Trata "SistemaExterior" como None para origem e destino.
                        # Usa None se o ID for "SistemaExterior" (case-insensitive)
                        id_origem = id_origem_str if id_origem_str.lower() != "sistemaexterior" else None
                        id_destino = id_destino_str if id_destino_str.lower() != "sistemaexterior" else None

                        # Obtém ou cria o Processo de origem.
                        processo_origem = None
                        if id_origem:
                            # Se o processo de origem já foi criado, usa a instância existente.
                            if id_origem in processos_criados:
                                processo_origem = processos_criados[id_origem]
                            else:
                                # Se não, cria um novo Processo, adiciona à rede e ao dicionário de criados.
                                processo_origem = Processo(id=id_origem, nome=nome_origem)
                                rede_processos.adicionar_processo(processo_origem) # Adiciona à lista da RedeProcessos
                                processos_criados[id_origem] = processo_origem

                        # Obtém ou cria o Processo de destino.
                        processo_destino = None
                        if id_destino:
                             # Se o processo de destino já foi criado, usa a instância existente.
                            if id_destino in processos_criados:
                                processo_destino = processos_criados[id_destino]
                            else:
                                # Se não, cria um novo Processo, adiciona à rede e ao dicionário de criados.
                                processo_destino = Processo(id=id_destino, nome=nome_destino)
                                rede_processos.adicionar_processo(processo_destino) # Adiciona à lista da RedeProcessos
                                processos_criados[id_destino] = processo_destino

                        # Converte a quantidade para float. Trata possíveis erros de conversão.
                        try:
                            quantidade = float(quantidade_str)
                            if quantidade < 0:
                                print(f"Aviso na linha: Quantidade negativa '{quantidade_str}' para o fluxo '{id_fluxo}'. Usando valor absoluto.")
                                quantidade = abs(quantidade) # Emergia lida com quantidades positivas
                        except ValueError:
                            print(f"Erro na linha: Quantidade '{quantidade_str}' não é um número válido para o fluxo '{id_fluxo}'. Pulando esta linha.")
                            continue # Pula a linha se a quantidade não for um número válido

                        # Cria o objeto Fluxo.
                        fluxo = Fluxo(
                            id=id_fluxo,
                            nome=nome_fluxo,
                            origem=processo_origem, # Pode ser None
                            destino=processo_destino, # Pode ser None
                            quantidade=quantidade,
                            unidade=unidade,
                            tipo=tipo_fluxo
                        )

                        # Adiciona o fluxo à rede.
                        # O método adicionar_fluxo da RedeProcessos já cuida de não adicionar duplicatas.
                        rede_processos.adicionar_fluxo(fluxo) # Adiciona à lista da RedeProcessos

                        # Associa o fluxo aos processos de origem e destino (se não forem None).
                        # Os métodos associar_origem/destino do Fluxo já adicionam o fluxo
                        # às listas de entradas/saídas dos Processos, garantindo a consistência.
                        if processo_origem:
                            fluxo.associar_origem(processo_origem) # Estabelece a conexão de volta para o Processo
                        if processo_destino:
                            fluxo.associar_destino(processo_destino) # Estabelece a conexão de volta para o Processo


                print("Importação de dados LCI concluída.")
                # Opcional: Verificar conectividade básica após a importação
                # if not rede_processos.validar_conectividade():
                #      print("Aviso: A rede importada pode ter problemas de conectividade.")

                return True

            except FileNotFoundError:
                # Este caso deveria ser pego pela conexão, mas é uma salvaguarda.
                print(f"Erro de importação: Arquivo não encontrado em {self.conexao_info}")
                return False # Indica que a importação falhou
            except Exception as e:
                # Captura quaisquer outros erros durante a leitura ou criação de objetos.
                print(f"Erro inesperado durante a importação de dados LCI: {e}")
                # Em caso de erro, talvez seja bom limpar a rede que foi parcialmente populada.
                # Já limpamos no início, mas podemos garantir que esteja limpa em caso de falha.
                rede_processos.lista_processos.clear()
                rede_processos.lista_fluxos.clear()
                return False # Indica que a importação falhou


        # Adicionar lógica de importação para outros tipos aqui
        else:
            print(f"Tipo de fonte de dados LCI '{self.tipo}' não suportado para importação.")
            return False # Indica que a importação falhou


    # Método para serializar o objeto BaseDadosLCI para um dicionário.
    # Usado para salvar o estado do projeto.
    def to_dict(self) -> Dict[str, Any]:
        """
        Serializa o objeto BaseDadosLCI para um dicionário.

        Returns:
            Dict[str, Any]: Um dicionário representando o estado da BaseDadosLCI.
        """
        return {
            'tipo': self.tipo,
            'conexao_info': self.conexao_info
            # Não precisamos serializar _conectado, pois é estado temporário
        }

    # Método de classe para desserializar um dicionário (geralmente vindo de JSON) de volta para um objeto BaseDadosLCI.
    # Usado para carregar o estado do projeto.
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseDadosLCI':
        """
        Desserializa um dicionário para criar um objeto BaseDadosLCI.

        Args:
            data (Dict[str, Any]): O dicionário contendo os dados da BaseDadosLCI.

        Returns:
            BaseDadosLCI: Uma nova instância de BaseDadosLCI.
        """
        tipo = data.get('tipo', 'Desconhecido') # Usa .get para lidar com chave ausente e fornecer padrão
        conexao_info = data.get('conexao_info', '') # Usa .get para lidar com chave ausente e fornecer padrão
        return cls(tipo=tipo, conexao_info=conexao_info)