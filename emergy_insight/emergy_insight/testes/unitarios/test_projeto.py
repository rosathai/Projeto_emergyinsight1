import unittest
import os
import json
from unittest.mock import patch, mock_open
from emergy_insight.modelo.projeto import ProjetoAnalise
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.resultado import ResultadoAnalise

# Testes unitários para a classe ProjetoAnalise.
# Verifica o gerenciamento do ciclo de vida de um projeto (criação, abertura, salvamento, fechamento).
class TestProjetoAnalise(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria uma instância de ProjetoAnalise e objetos associados para uso nos testes.
    def setUp(self):
        """Configura um objeto ProjetoAnalise e associações para os testes."""
        self.projeto = ProjetoAnalise(nome="Meu Projeto", descricao="Descrição Teste")
        self.rede_mock = RedeProcessos() # Mock ou instância real simples
        self.parametros_mock = ParametrosCalculo() # Mock ou instância real simples
        self.resultado_mock = ResultadoAnalise(0.0, None, None, None) # Mock ou instância real simples

    # Testa a inicialização de um objeto ProjetoAnalise.
    # Verifica se os atributos são definidos corretamente no construtor e se as associações são None inicialmente.
    def test_inicializacao(self):
        """Testa se o projeto é inicializado corretamente."""
        self.assertEqual(self.projeto.nome, "Meu Projeto")
        self.assertEqual(self.projeto.descricao, "Descrição Teste")
        self.assertIsNone(self.projeto.caminho_arquivo)
        self.assertIsNone(self.projeto.rede_processos)
        self.assertIsNone(self.projeto.parametros_calculo)
        self.assertIsNone(self.projeto.resultado)
        self.assertEqual(self.projeto.status, "Novo") # Status inicial

    # Testa a criação de um novo projeto (método de classe).
    def test_criar_novo(self):
        """Testa a criação de um novo projeto usando o método de classe."""
        novo_projeto = ProjetoAnalise.criar_novo("Projeto Novo", "Nova Descrição")
        self.assertIsInstance(novo_projeto, ProjetoAnalise)
        self.assertEqual(novo_projeto.nome, "Projeto Novo")
        self.assertEqual(novo_projeto.descricao, "Nova Descrição")
        self.assertIsNone(novo_projeto.caminho_arquivo)
        self.assertIsNone(novo_projeto.rede_processos)
        self.assertIsNone(novo_projeto.parametros_calculo)
        self.assertIsNone(novo_projeto.resultado)
        self.assertEqual(novo_projeto.status, "Novo")

    # Testa a associação de um objeto RedeProcessos ao projeto.
    def test_associar_rede(self):
        """Testa a associação de uma rede ao projeto."""
        self.projeto.associar_rede(self.rede_mock)
        self.assertEqual(self.projeto.rede_processos, self.rede_mock)
        self.assertEqual(self.projeto.status, "Rede Associada") # Status atualizado

    # Testa a associação de um objeto ParametrosCalculo ao projeto.
    def test_associar_parametros(self):
        """Testa a associação de parâmetros ao projeto."""
        self.projeto.associar_parametros(self.parametros_mock)
        self.assertEqual(self.projeto.parametros_calculo, self.parametros_mock)
        # O status não muda necessariamente só por adicionar parâmetros,
        # mas podemos adicionar lógica se for o caso. Mantemos o status anterior.

    # Testa a associação de um objeto ResultadoAnalise ao projeto.
    def test_associar_resultados(self):
        """Testa a associação de resultados ao projeto."""
        self.projeto.associar_resultados(self.resultado_mock)
        self.assertEqual(self.projeto.resultado, self.resultado_mock)
        self.assertEqual(self.projeto.status, "Resultados Calculados") # Status atualizado

    # Testa o fechamento do projeto.
    # Verifica se as associações são resetadas e o status é atualizado.
    def test_fechar(self):
        """Testa o fechamento do projeto."""
        # Associa objetos primeiro
        self.projeto.associar_rede(self.rede_mock)
        self.projeto.associar_parametros(self.parametros_mock)
        self.projeto.associar_resultados(self.resultado_mock)
        self.projeto.caminho_arquivo = "/caminho/fake/projeto.json" # Define um caminho para simular um projeto salvo

        self.projeto.fechar()

        self.assertIsNone(self.projeto.caminho_arquivo)
        self.assertIsNone(self.projeto.rede_processos)
        self.assertIsNone(self.projeto.parametros_calculo)
        self.assertIsNone(self.projeto.resultado)
        self.assertEqual(self.projeto.status, "Fechado") # Status final

    # Testa o salvamento do projeto.
    # Usa mocking para simular a escrita em arquivo.
    # Verifica se os dados corretos são serializados (json) e escritos.
    @patch('builtins.open', new_callable=mock_open) # Mocka a função open()
    @patch('json.dump') # Mocka a função json.dump()
    @patch('os.makedirs') # Mocka os.makedirs caso o diretório não exista
    def test_salvar(self, mock_makedirs, mock_json_dump, mock_file_open):
        """Testa o salvamento do projeto."""
        # Prepara o projeto com alguns dados (mock)
        self.projeto.associar_rede(self.rede_mock)
        self.projeto.associar_parametros(self.parametros_mock)
        self.projeto.associar_resultados(self.resultado_mock) # Adiciona resultados
        self.projeto.status = "Pronto para Salvar" # Define um status

        # Define um caminho de arquivo para o projeto
        caminho = "/caminho/fake/meu_projeto.ei" # Extensão ".ei" para Emergy Insight
        self.projeto.caminho_arquivo = caminho

        # Chama o método salvar
        self.projeto.salvar()

        # Verifica se json.dump foi chamado com os dados corretos
        # Precisamos simular a estrutura que seria serializada.
        # A serialização JSON direta pode não funcionar para objetos complexos
        # como Processo e Fluxo. Em uma implementação real, precisaríamos
        # de métodos de serialização/desserialização dentro das classes
        # ou usar uma biblioteca como `dill` ou implementar JSONEncoder customizado.
        # Para este teste, vamos simular o que *deveria* ser serializado (uma representação dict).

        # Mocka os métodos de serialização das classes associadas
        with patch.object(self.rede_mock, 'to_dict', return_value={'processos': [], 'fluxos': []}), \
             patch.object(self.parametros_mock, 'to_dict', return_value={'fronteira': 'teste', 'uevs': {}, 'indices': []}), \
             patch.object(self.resultado_mock, 'to_dict', return_value={'emergia_total': 0.0, 'tabela_fluxos': [], 'tabela_indices': [], 'diagrama': None}):

            # Cria o dicionário esperado que seria serializado
            expected_data = {
                'nome': self.projeto.nome,
                'descricao': self.projeto.descricao,
                'status': self.projeto.status,
                'rede_processos': self.rede_mock.to_dict(), # Chamada mockada
                'parametros_calculo': self.parametros_mock.to_dict(), # Chamada mockada
                'resultado': self.resultado_mock.to_dict() # Chamada mockada
            }

            self.projeto.salvar() # Chama salvar novamente após configurar os mocks internos

            # Verifica se open foi chamado com o caminho e modo corretos
            mock_file_open.assert_called_once_with(caminho, 'w', encoding='utf-8')
            # Verifica se json.dump foi chamado com os dados esperados e o manipulador de arquivo mockado
            mock_json_dump.assert_called_once_with(expected_data, mock_file_open(), indent=4)
            # Verifica se o status foi atualizado para 'Salvo'
            self.assertEqual(self.projeto.status, "Salvo")

    # Testa o salvamento do projeto sem um caminho de arquivo definido.
    # Deve lançar um erro ou retornar False.
    def test_salvar_sem_caminho(self):
        """Testa que salvar sem caminho lança um erro ou falha."""
        # Remove o caminho de arquivo
        self.projeto.caminho_arquivo = None

        # Testa se uma exceção apropriada é levantada
        with self.assertRaisesRegex(ValueError, "Caminho do arquivo não definido"):
             self.projeto.salvar()
        # Verifica se o status permanece inalterado ou reflete o erro
        self.assertEqual(self.projeto.status, "Novo") # Status original antes da tentativa de salvar

    # Testa a abertura de um projeto existente a partir de um arquivo.
    # Usa mocking para simular a leitura de um arquivo JSON.
    @patch('builtins.open', new_callable=mock_open, read_data=json.dumps({
        'nome': 'Projeto Carregado',
        'descricao': 'Descrição Carregada',
        'status': 'Salvo Anteriormente',
        # Dados serializados da rede, parâmetros e resultado (mock)
        'rede_processos': {'processos': [{'id': 'P1', 'nome': 'Proc Carregado'}], 'fluxos': []},
        'parametros_calculo': {'fronteira': 'Sistema Carregado', 'uevs': {'Item': 100}, 'indices': ['NEYR']},
        'resultado': {'emergia_total': 1000.0, 'tabela_fluxos': [], 'tabela_indices': [], 'diagrama': None}
    }))
    @patch('json.load') # Mocka a função json.load()
    # Precisamos mockar os métodos de desserialização nas classes modelo
    @patch('emergy_insight.modelo.rede_processos.RedeProcessos.from_dict', return_value=RedeProcessos())
    @patch('emergy_insight.modelo.parametros.ParametrosCalculo.from_dict', return_value=ParametrosCalculo())
    @patch('emergy_insight.modelo.resultado.ResultadoAnalise.from_dict', return_value=ResultadoAnalise(0.0, None, None, None))
    def test_abrir(self, mock_resultado_from_dict, mock_parametros_from_dict, mock_rede_from_dict, mock_json_load, mock_file_open):
        """Testa a abertura de um projeto a partir de um arquivo."""
        caminho = "/caminho/fake/projeto_existente.ei"

        # Configura json.load para retornar os dados simulados lidos pelo mock_open
        # json.load(f) vai ler do mock_file_open()
        mock_json_load.return_value = json.loads(mock_file_open.read_data)

        # Chama o método de classe abrir
        projeto_carregado = ProjetoAnalise.abrir(caminho)

        # Verifica se open foi chamado com o caminho e modo corretos
        mock_file_open.assert_called_once_with(caminho, 'r', encoding='utf-8')
        # Verifica se json.load foi chamado
        mock_json_load.assert_called_once_with(mock_file_open())

        # Verifica se os atributos do projeto carregado estão corretos
        self.assertIsInstance(projeto_carregado, ProjetoAnalise)
        self.assertEqual(projeto_carregado.nome, 'Projeto Carregado')
        self.assertEqual(projeto_carregado.descricao, 'Descrição Carregada')
        self.assertEqual(projeto_carregado.caminho_arquivo, caminho)
        self.assertEqual(projeto_carregado.status, 'Salvo Anteriormente')

        # Verifica se os métodos from_dict foram chamados para as associações
        mock_rede_from_dict.assert_called_once()
        mock_parametros_from_dict.assert_called_once()
        mock_resultado_from_dict.assert_called_once() # Pode ser chamado mesmo se resultado for None/vazio no arquivo

        # Verifica se as associações foram feitas (usando os retornos dos mocks)
        self.assertIsInstance(projeto_carregado.rede_processos, RedeProcessos)
        self.assertIsInstance(projeto_carregado.parametros_calculo, ParametrosCalculo)
        # O resultado pode ser None se não estiver no arquivo ou se from_dict retornar None
        self.assertIsInstance(projeto_carregado.resultado, ResultadoAnalise) # O mock retorna uma instância

        self.assertEqual(projeto_carregado.status, "Carregado") # Status final após carregar

    # Testa a abertura de um projeto que não existe (arquivo não encontrado).
    @patch('builtins.open', new_callable=mock_open)
    def test_abrir_arquivo_inexistente(self, mock_file_open):
        """Testa a abertura de um arquivo inexistente."""
        caminho = "/caminho/fake/arquivo_inexistente.ei"

        # Configura o mock open para levantar FileNotFoundError
        mock_file_open.side_effect = FileNotFoundError

        # Testa se FileNotFoundError é levantada
        with self.assertRaises(FileNotFoundError):
             ProjetoAnalise.abrir(caminho)

    # Teste para verificar a serialização para dicionário (usado no salvar)
    def test_to_dict(self):
        """Testa a serialização do projeto para dicionário."""
        self.projeto.associar_rede(self.rede_mock)
        self.projeto.associar_parametros(self.parametros_mock)
        self.projeto.associar_resultados(self.resultado_mock)
        self.projeto.status = "Completo"

        # Mocka os métodos to_dict das classes associadas para controlar o retorno
        with patch.object(self.rede_mock, 'to_dict', return_value={'rede_data': '...'}), \
             patch.object(self.parametros_mock, 'to_dict', return_value={'parametros_data': '...'}), \
             patch.object(self.resultado_mock, 'to_dict', return_value={'resultado_data': '...'}):

            projeto_dict = self.projeto.to_dict()

            # Verifica se o dicionário resultante tem a estrutura esperada
            self.assertIsInstance(projeto_dict, dict)
            self.assertEqual(projeto_dict.get('nome'), "Meu Projeto")
            self.assertEqual(projeto_dict.get('descricao'), "Descrição Teste")
            self.assertEqual(projeto_dict.get('status'), "Completo")
            self.assertIn('rede_processos', projeto_dict)
            self.assertIn('parametros_calculo', projeto_dict)
            self.assertIn('resultado', projeto_dict)

            # Verifica se os valores das chaves associadas correspondem aos retornos dos mocks
            self.assertEqual(projeto_dict['rede_processos'], {'rede_data': '...'})
            self.assertEqual(projeto_dict['parametros_calculo'], {'parametros_data': '...'})
            self.assertEqual(projeto_dict['resultado'], {'resultado_data': '...'})

    # Teste para verificar a desserialização de dicionário (usado no abrir)
    def test_from_dict(self):
        """Testa a desserialização de dicionário para objeto ProjetoAnalise."""
        projeto_data = {
            'nome': 'Projeto From Dict',
            'descricao': 'Descrição From Dict',
            'status': 'Serializado',
            # Dados simulados que from_dict usaria para chamar os from_dict das classes associadas
            'rede_processos': {'rede_data': '...'},
            'parametros_calculo': {'parametros_data': '...'},
            'resultado': {'resultado_data': '...'}
        }

        # Mocka os métodos from_dict das classes associadas para controlar o retorno
        mock_rede = RedeProcessos()
        mock_parametros = ParametrosCalculo()
        mock_resultado = ResultadoAnalise(123.45, MockDataTable([]), MockDataTable([]))

        with patch('emergy_insight.modelo.rede_processos.RedeProcessos.from_dict', return_value=mock_rede) as mock_rede_from_dict, \
             patch('emergy_insight.modelo.parametros.ParametrosCalculo.from_dict', return_value=mock_parametros) as mock_parametros_from_dict, \
             patch('emergy_insight.modelo.resultado.ResultadoAnalise.from_dict', return_value=mock_resultado) as mock_resultado_from_dict:

            projeto = ProjetoAnalise.from_dict(projeto_data)

            # Verifica se o objeto ProjetoAnalise foi criado corretamente
            self.assertIsInstance(projeto, ProjetoAnalise)
            self.assertEqual(projeto.nome, 'Projeto From Dict')
            self.assertEqual(projeto.descricao, 'Descrição From Dict')
            self.assertEqual(projeto.status, 'Serializado')

            # Verifica se os métodos from_dict das classes associadas foram chamados com os dados corretos
            mock_rede_from_dict.assert_called_once_with(projeto_data['rede_processos'])
            mock_parametros_from_dict.assert_called_once_with(projeto_data['parametros_calculo'])
            mock_resultado_from_dict.assert_called_once_with(projeto_data['resultado'])

            # Verifica se as associações foram feitas corretamente usando os objetos mock retornados
            self.assertEqual(projeto.rede_processos, mock_rede)
            self.assertEqual(projeto.parametros_calculo, mock_parametros)
            self.assertEqual(projeto.resultado, mock_resultado)

    # Teste para desserialização quando algumas associações são None no dicionário
    def test_from_dict_com_none(self):
        """Testa a desserialização de dicionário com valores None para associações."""
        projeto_data_none = {
            'nome': 'Projeto Com None',
            'descricao': 'Descrição Com None',
            'status': 'Incompleto',
            'rede_processos': None,
            'parametros_calculo': None,
            'resultado': None
        }

        # Não precisamos mockar from_dict para as classes associadas, pois eles não serão chamados
        projeto = ProjetoAnalise.from_dict(projeto_data_none)

        self.assertIsInstance(projeto, ProjetoAnalise)
        self.assertEqual(projeto.nome, 'Projeto Com None')
        self.assertEqual(projeto.descricao, 'Descrição Com None')
        self.assertEqual(projeto.status, 'Incompleto')
        self.assertIsNone(projeto.rede_processos)
        self.assertIsNone(projeto.parametros_calculo)
        self.assertIsNone(projeto.resultado)


if __name__ == '__main__':
    unittest.main()