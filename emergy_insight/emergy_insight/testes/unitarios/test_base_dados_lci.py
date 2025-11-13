import unittest
from unittest.mock import patch, mock_open
from emergy_insight.dados.base_dados_lci import BaseDadosLCI
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# Testes unitários para a classe BaseDadosLCI.
# Verifica as funcionalidades de conexão, validação de formato e importação de dados LCI.
class TestBaseDadosLCI(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria uma instância de BaseDadosLCI para uso nos testes.
    def setUp(self):
        """Configura um objeto BaseDadosLCI para os testes."""
        self.base_lci = BaseDadosLCI(tipo="CSV", conexao_info="/caminho/fake/lci_data.csv")
        self.rede_mock = RedeProcessos() # Mock ou instância real simples de RedeProcessos

    # Testa a inicialização de um objeto BaseDadosLCI.
    def test_inicializacao(self):
        """Testa se a base LCI é inicializada corretamente."""
        self.assertEqual(self.base_lci.tipo, "CSV")
        self.assertEqual(self.base_lci.conexao_info, "/caminho/fake/lci_data.csv")
        self.assertFalse(self.base_lci._conectado) # Atributo interno, inicialmente False

    # Testa a simulação de conexão.
    # Como é uma simulação, apenas verificamos se o atributo interno é atualizado.
    def test_conectar(self):
        """Testa a simulação de conexão."""
        self.base_lci.conectar()
        self.assertTrue(self.base_lci._conectado)

    # Testa a validação de um formato de arquivo CSV válido (simulado).
    # Usa mocking para simular a leitura do arquivo.
    @patch('builtins.open', new_callable=mock_open, read_data="ID_Origem,Nome_Origem,ID_Destino,Nome_Destino,ID_Fluxo,Nome_Fluxo,Quantidade,Unidade,Tipo\nP1,Proc1,P2,Proc2,F1,MatA,10.5,kg,Material\n")
    @patch('csv.reader') # Mocka o csv.reader
    def test_validar_formato_csv_valido(self, mock_csv_reader, mock_file_open):
        """Testa a validação de formato para CSV válido."""
        # Configura o mock_csv_reader para retornar as linhas esperadas
        mock_csv_reader.return_value = [
            ["ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino", "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"],
            ["P1", "Proc1", "P2", "Proc2", "F1", "MatA", "10.5", "kg", "Material"]
        ]

        self.base_lci.tipo = "CSV" # Garante que o tipo está correto
        self.assertTrue(self.base_lci.validar_formato())
        # Verifica se open foi chamado com o caminho e modo corretos
        mock_file_open.assert_called_once_with(self.base_lci.conexao_info, 'r', encoding='utf-8')
        # Verifica se csv.reader foi chamado
        mock_csv_reader.assert_called_once()

    # Testa a validação de um formato de arquivo CSV inválido (colunas incorretas - simulado).
    @patch('builtins.open', new_callable=mock_open, read_data="Coluna1,Coluna2\nDado1,Dado2\n")
    @patch('csv.reader')
    def test_validar_formato_csv_invalido(self, mock_csv_reader, mock_file_open):
        """Testa a validação de formato para CSV inválido."""
        # Configura o mock_csv_reader para retornar colunas inesperadas
        mock_csv_reader.return_value = [
            ["Coluna1", "Coluna2"],
            ["Dado1", "Dado2"]
        ]

        self.base_lci.tipo = "CSV"
        self.assertFalse(self.base_lci.validar_formato())
        mock_file_open.assert_called_once_with(self.base_lci.conexao_info, 'r', encoding='utf-8')
        mock_csv_reader.assert_called_once()


    # Testa a importação de dados LCI a partir de um arquivo CSV válido (simulado).
    # Usa mocking para simular a leitura do arquivo e verifica se a RedeProcessos
    # é populada corretamente.
    @patch('builtins.open', new_callable=mock_open, read_data="ID_Origem,Nome_Origem,ID_Destino,Nome_Destino,ID_Fluxo,Nome_Fluxo,Quantidade,Unidade,Tipo\nP1,Proc1,P2,Proc2,F1,MatA,10.5,kg,Material\nP2,Proc2,P3,Proc3,F2,EnergiaB,50.0,kWh,Energia\nSistemaExterior,Fonte Primaria,P1,Proc1,F3,Agua,20.0,L,Material\nP3,Proc3,SistemaExterior,Residuo Final,F4,CO2,1.0,kg,Emissão\n")
    @patch('csv.reader')
    def test_importar_para_rede_csv(self, mock_csv_reader, mock_file_open):
        """Testa a importação de dados CSV para a RedeProcessos."""
        # Configura o mock_csv_reader para retornar dados LCI completos
        mock_csv_reader.return_value = [
             ["ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino", "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"],
             ["P1", "Proc1", "P2", "Proc2", "F1", "MatA", "10.5", "kg", "Material"],
             ["P2", "Proc2", "P3", "Proc3", "F2", "EnergiaB", "50.0", "kWh", "Energia"],
             ["SistemaExterior", "Fonte Primaria", "P1", "Proc1", "F3", "Agua", "20.0", "L", "Material"], # Fluxo de entrada
             ["P3", "Proc3", "SistemaExterior", "Residuo Final", "F4", "CO2", "1.0", "kg", "Emissão"] # Fluxo de saída
        ]

        self.base_lci.tipo = "CSV"
        # O método importar_para_rede deve retornar True/False e popular a rede passada
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        self.assertTrue(importacao_sucesso)
        mock_file_open.assert_called_once_with(self.base_lci.conexao_info, 'r', encoding='utf-8')
        mock_csv_reader.assert_called_once()

        # Verifica se a rede mockada foi populada corretamente
        self.assertEqual(len(self.rede_mock.lista_processos), 3) # P1, P2, P3
        self.assertEqual(len(self.rede_mock.lista_fluxos), 4) # F1, F2, F3, F4

        # Verifica a existência de alguns elementos e suas propriedades básicas
        p1 = self.rede_mock.get_processo_por_id("P1")
        self.assertIsNotNone(p1)
        self.assertEqual(p1.nome, "Proc1")
        self.assertEqual(len(p1.entradas), 1) # F3
        self.assertEqual(len(p1.saidas), 1) # F1

        f1 = self.rede_mock.get_fluxo_por_id("F1")
        self.assertIsNotNone(f1)
        self.assertEqual(f1.nome, "MatA")
        self.assertEqual(f1.quantidade, 10.5)
        self.assertEqual(f1.unidade, "kg")
        self.assertEqual(f1.tipo, "Material")
        self.assertEqual(f1.origem.id, "P1")
        self.assertEqual(f1.destino.id, "P2")

        f3 = self.rede_mock.get_fluxo_por_id("F3") # Fluxo de entrada do sistema
        self.assertIsNotNone(f3)
        self.assertEqual(f3.origem, None) # Origem None para SistemaExterior
        self.assertEqual(f3.destino.id, "P1")

        f4 = self.rede_mock.get_fluxo_por_id("F4") # Fluxo de saída do sistema
        self.assertIsNotNone(f4)
        self.assertEqual(f4.origem.id, "P3")
        self.assertEqual(f4.destino, None) # Destino None para SistemaExterior


    # Testa a importação quando ocorre um erro (ex: arquivo não encontrado - simulado).
    @patch('builtins.open', new_callable=mock_open)
    def test_importar_para_rede_arquivo_inexistente(self, mock_file_open):
        """Testa importação quando o arquivo LCI não existe."""
        mock_file_open.side_effect = FileNotFoundError # Simula FileNotFoundError

        self.base_lci.tipo = "CSV"
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        self.assertFalse(importacao_sucesso) # A importação deve falhar
        self.assertEqual(len(self.rede_mock.lista_processos), 0) # A rede deve permanecer vazia
        self.assertEqual(len(self.rede_mock.lista_fluxos), 0) # A rede deve permanecer vazia

    # Testa a importação quando o formato é inválido antes de processar.
    # Usa mocking para simular a leitura do arquivo.
    @patch.object(BaseDadosLCI, 'validar_formato', return_value=False) # Mocka validar_formato para retornar False
    def test_importar_para_rede_formato_invalido(self, mock_validar_formato):
        """Testa importação quando o formato é inválido."""
        self.base_lci.tipo = "CSV"
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        self.assertFalse(importacao_sucesso) # A importação deve falhar
        self.assertEqual(len(self.rede_mock.lista_processos), 0) # A rede deve permanecer vazia
        self.assertEqual(len(self.rede_mock.lista_fluxos), 0) # A rede deve permanecer vazia
        mock_validar_formato.assert_called_once() # Validação deve ter sido chamada

    # Testa a importação com dados CSV malformados (ex: quantidade não numérica).
    # Usa mocking para simular a leitura do arquivo.
    @patch('builtins.open', new_callable=mock_open, read_data="ID_Origem,Nome_Origem,ID_Destino,Nome_Destino,ID_Fluxo,Nome_Fluxo,Quantidade,Unidade,Tipo\nP1,Proc1,P2,Proc2,F1,MatA,abc,kg,Material\n")
    @patch('csv.reader')
    def test_importar_para_rede_dados_malformados(self, mock_csv_reader, mock_file_open):
        """Testa importação com dados CSV malformados (quantidade não numérica)."""
         # Configura o mock_csv_reader para retornar dados com erro
        mock_csv_reader.return_value = [
            ["ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino", "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"],
            ["P1", "Proc1", "P2", "Proc2", "F1", "MatA", "abc", "kg", "Material"] # Quantidade inválida
        ]

        self.base_lci.tipo = "CSV"
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        self.assertFalse(importacao_sucesso) # A importação deve falhar
        self.assertEqual(len(self.rede_mock.lista_processos), 0) # A rede deve permanecer vazia
        self.assertEqual(len(self.rede_mock.lista_fluxos), 0) # A rede deve permanecer vazia
        mock_file_open.assert_called_once_with(self.base_lci.conexao_info, 'r', encoding='utf-8')
        mock_csv_reader.assert_called_once()

    # Testa a importação com linha vazia ou malformada no meio dos dados.
    @patch('builtins.open', new_callable=mock_open, read_data="Header,...\nData1,...\n\nData3,...\n")
    @patch('csv.reader')
    def test_importar_para_rede_linha_vazia_ou_malformada(self, mock_csv_reader, mock_file_open):
        """Testa importação com linha vazia ou malformada no meio dos dados."""
        mock_csv_reader.return_value = [
             ["ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino", "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"],
             ["P1", "Proc1", "P2", "Proc2", "F1", "MatA", "10.5", "kg", "Material"],
             [], # Linha vazia
             ["P2", "Proc2", "P3", "Proc3", "F2", "EnergiaB", "50.0", "kWh", "Energia"]
        ]

        self.base_lci.tipo = "CSV"
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        # Dependendo da robustez do parser, pode falhar ou pular a linha.
        # Nossa implementação atual (abaixo) pularia a linha vazia se não causar IndexError.
        # Se a linha tem algum dado mas número errado de colunas, csv.reader pode lançar erro ou retornar lista curta.
        # Vamos assumir que nosso parser básico vai tentar processar e falhar se dados essenciais estiverem faltando/inválidos.
        # O teste deve refletir o comportamento da implementação.
        # Com a implementação básica, uma linha [] resultaria em IndexError.

        # Para este teste, vamos simular uma linha com campos faltando que cause erro.
        mock_csv_reader.return_value = [
             ["ID_Origem", "Nome_Origem", "ID_Destino", "Nome_Destino", "ID_Fluxo", "Nome_Fluxo", "Quantidade", "Unidade", "Tipo"],
             ["P1", "Proc1", "P2", "Proc2", "F1", "MatA", "10.5", "kg", "Material"],
             ["P2"], # Linha incompleta
             ["P3", "Proc3", "P4", "Proc4", "F3", "SaidaC", "5.0", "m", "Outro"]
        ]

        self.base_lci.tipo = "CSV"
        importacao_sucesso = self.base_lci.importar_para_rede(self.rede_mock)

        self.assertFalse(importacao_sucesso) # A importação deve falhar
        self.assertEqual(len(self.rede_mock.lista_processos), 0) # A rede deve permanecer vazia
        self.assertEqual(len(self.rede_mock.lista_fluxos), 0) # A rede deve permanecer vazia
        mock_file_open.assert_called_once_with(self.base_lci.conexao_info, 'r', encoding='utf-8')
        mock_csv_reader.assert_called_once()


if __name__ == '__main__':
    unittest.main()