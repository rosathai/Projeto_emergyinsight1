import unittest
import os
from unittest.mock import patch, mock_open
import io # Para simular arquivos em memória

# Importa as classes que serão testadas em conjunto
from emergy_insight.dados.base_dados_lci import BaseDadosLCI
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.motor_calculo import MotorCalculoEmergetico
from emergy_insight.modelo.projeto import ProjetoAnalise # Para testar o fluxo completo
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo
from emergy_insight.modelo.resultado import ResultadoAnalise # Para verificações no resultado

# --- Dados de Teste ---
# Exemplo de dados LCI em formato CSV para simular um arquivo.
# Inclui 3 processos (P1, P2, P3) e 4 fluxos.
# F1: P1 -> P2 (Material)
# F2: P2 -> P3 (Energia)
# F3: SistemaExterior -> P1 (Recurso Primário)
# F4: P3 -> SistemaExterior (Produto Final)
# F5: SistemaExterior -> P2 (Serviço Humano) - Exemplo de entrada direta em processo intermediário
# F6: P1 -> SistemaExterior (Resíduo) - Exemplo de saída intermediária
LCI_DATA_CSV_EXEMPLO = """ID_Origem,Nome_Origem,ID_Destino,Nome_Destino,ID_Fluxo,Nome_Fluxo,Quantidade,Unidade,Tipo
P1,Processo Producao,P2,Processo Transformacao,F1,Materia Prima,100.0,kg,Material
P2,Processo Transformacao,P3,Processo Finalizacao,F2,Energia Usada,500.0,kWh,Energia
SistemaExterior,Recurso Natural,P1,Processo Producao,F3,Recurso Primario,10.0,m3,Recurso Primario
P3,Processo Finalizacao,SistemaExterior,Produto Entregue,F4,Produto Final,1.0,unidade,Produto
SistemaExterior,Trabalho Humano,P2,Processo Transformacao,F5,Servico Humano,80.0,horas,Serviço
P1,Processo Producao,SistemaExterior,Residuo Gerado,F6,Residuo X,5.0,kg,Resíduo
"""

# --- Testes de Integração ---

# Testes para a integração entre BaseDadosLCI, Processo, Fluxo e RedeProcessos.
class TestIntegracaoImportacaoLCI(unittest.TestCase):
    """
    Testes de integração para o fluxo de importação de dados LCI.
    Verifica se a BaseDadosLCI popula corretamente a RedeProcessos.
    """
    def setUp(self):
        """Configura objetos necessários para os testes de importação."""
        self.rede = RedeProcessos()
        # Caminho fake para o arquivo CSV simulado
        self.caminho_fake_csv = "/caminho/fake/lci_exemplo.csv"

    # Testa a importação bem-sucedida de dados LCI a partir do CSV simulado.
    # Verifica se a RedeProcessos resultante contém os processos e fluxos esperados,
    # e se as conexões (entradas/saídas nos processos) foram estabelecidas.
    @patch('builtins.open', new_callable=mock_open, read_data=LCI_DATA_CSV_EXEMPLO)
    @patch('os.path.exists', return_value=True) # Simula que o arquivo existe
    def test_importacao_csv_popula_rede(self, mock_exists, mock_file_open):
        """Testa se a importação CSV popula corretamente a rede de processos."""
        # Cria uma instância da BaseDadosLCI apontando para o arquivo fake
        base_lci = BaseDadosLCI(tipo="CSV", conexao_info=self.caminho_fake_csv)

        # Chama o método de importação
        importacao_sucesso = base_lci.importar_para_rede(self.rede)

        # Verifica se a importação foi bem-sucedida
        self.assertTrue(importacao_sucesso)

        # Verifica se a rede foi populada com os elementos esperados
        self.assertEqual(len(self.rede.lista_processos), 3) # P1, P2, P3
        self.assertEqual(len(self.rede.lista_fluxos), 6) # F1, F2, F3, F4, F5, F6

        # Verifica a existência e conexões de processos específicos
        p1 = self.rede.get_processo_por_id("P1")
        p2 = self.rede.get_processo_por_id("P2")
        p3 = self.rede.get_processo_por_id("P3")

        self.assertIsNotNone(p1)
        self.assertIsNotNone(p2)
        self.assertIsNotNone(p3)

        # Verifica as entradas e saídas dos processos
        self.assertEqual(len(p1.entradas), 1) # F3
        self.assertEqual(len(p1.saidas), 2) # F1, F6

        self.assertEqual(len(p2.entradas), 2) # F1, F5
        self.assertEqual(len(p2.saidas), 1) # F2

        self.assertEqual(len(p3.entradas), 1) # F2
        self.assertEqual(len(p3.saidas), 1) # F4

        # Verifica a existência e propriedades de fluxos específicos
        f1 = self.rede.get_fluxo_por_id("F1")
        f3 = self.rede.get_fluxo_por_id("F3")
        f4 = self.rede.get_fluxo_por_id("F4")
        f5 = self.rede.get_fluxo_por_id("F5") # Fluxo de entrada direto em P2

        self.assertIsNotNone(f1)
        self.assertEqual(f1.origem, p1)
        self.assertEqual(f1.destino, p2)
        self.assertEqual(f1.quantidade, 100.0)
        self.assertEqual(f1.unidade, "kg")

        self.assertIsNotNone(f3)
        self.assertIsNone(f3.origem) # Origem do sistema exterior
        self.assertEqual(f3.destino, p1)
        self.assertEqual(f3.quantidade, 10.0)

        self.assertIsNotNone(f4)
        self.assertEqual(f4.origem, p3)
        self.assertIsNone(f4.destino) # Destino para o sistema exterior
        self.assertEqual(f4.quantidade, 1.0)

        self.assertIsNotNone(f5)
        self.assertIsNone(f5.origem) # Origem do sistema exterior
        self.assertEqual(f5.destino, p2) # Entrada direta em P2
        self.assertEqual(f5.quantidade, 80.0)
        self.assertEqual(f5.unidade, "horas")
        self.assertEqual(f5.tipo, "Serviço")


# Testes para a integração entre MotorCalculoEmergetico, RedeProcessos, ParametrosCalculo e ResultadoAnalise.
class TestIntegracaoCalculoEmergetico(unittest.TestCase):
    """
    Testes de integração para o fluxo de cálculo emergético.
    Verifica se o MotorCalculoEmergetico utiliza os dados da RedeProcessos
    e ParametrosCalculo para produzir um ResultadoAnalise correto.
    """
    def setUp(self):
        """Configura objetos necessários para os testes de cálculo."""
        self.rede = RedeProcessos()
        self.parametros = ParametrosCalculo()
        self.motor = MotorCalculoEmergetico()

        # --- Criação de uma Rede Simples para Cálculo de Teste ---
        # Sistema: Processo A (entrada de Recurso1 e Serviço1) -> Fluxo Produto -> Sistema Exterior
        self.p_a = Processo(id="PA", nome="Processo A")
        self.rede.adicionar_processo(self.p_a)

        # Fluxos de entrada primários (do SistemaExterior para PA)
        self.f_recurso1 = Fluxo(id="FR1", nome="Recurso 1", origem=None, destino=self.p_a, quantidade=10.0, unidade="unidadeR", tipo="Recurso Primario")
        self.f_servico1 = Fluxo(id="FSV1", nome="Serviço 1", origem=None, destino=self.p_a, quantidade=5.0, unidade="unidadeS", tipo="Serviço")
        self.rede.adicionar_fluxo(self.f_recurso1)
        self.rede.adicionar_fluxo(self.f_servico1)
        self.p_a.adicionar_entrada(self.f_recurso1)
        self.p_a.adicionar_entrada(self.f_servico1)

        # Fluxo de saída (de PA para SistemaExterior) - Produto
        self.f_produto = Fluxo(id="FPR1", nome="Produto 1", origem=self.p_a, destino=None, quantidade=2.0, unidade="unidadeP", tipo="Produto")
        self.rede.adicionar_fluxo(self.f_produto)
        self.p_a.adicionar_saida(self.f_produto)

        # --- Configuração de Parâmetros para Cálculo ---
        # Define alguns UEVs para os fluxos de entrada primários
        self.uev_recurso1 = 1.0e5 # sej/unidadeR
        self.uev_servico1 = 2.0e6 # sej/unidadeS
        self.parametros.adicionar_uev("Recurso Primario", self.uev_recurso1)
        self.parametros.adicionar_uev("Serviço", self.uev_servico1) # Usa o tipo do fluxo como chave UEV

        # Define os índices a serem calculados
        self.parametros.indices_selecionados = ["NEYR", "ELR", "ESI"]

    # Testa a execução completa do cálculo emergético para a rede simples.
    # Verifica se a emergia dos fluxos de entrada primários é calculada,
    # se a emergia total do sistema está correta, e se a transformidade
    # do produto final é calculada (assumindo que é o único output útil).
    def test_execucao_calculo_completo(self):
        """Testa a execução completa do cálculo emergético."""
        # Executa o motor de cálculo
        resultado = self.motor.executar(self.rede, self.parametros)

        # Verifica se um objeto ResultadoAnalise foi retornado
        self.assertIsInstance(resultado, ResultadoAnalise)

        # --- Verificações nos Resultados ---

        # Verifica se a emergia dos fluxos de entrada primários foi calculada e associada
        self.assertIsNotNone(self.f_recurso1.emergia_calculada)
        self.assertIsNotNone(self.f_servico1.emergia_calculada)
        self.assertIsNone(self.f_produto.emergia_calculada) # Saída não tem emergia absoluta, tem transformidade

        # Calcula a emergia esperada para os fluxos de entrada primários
        expected_emergia_recurso1 = self.f_recurso1.quantidade * self.uev_recurso1
        expected_emergia_servico1 = self.f_servico1.quantidade * self.uev_servico1

        # Verifica a emergia calculada nos objetos Fluxo
        self.assertEqual(self.f_recurso1.emergia_calculada, expected_emergia_recurso1)
        self.assertEqual(self.f_servico1.emergia_calculada, expected_emergia_servico1)

        # A emergia total do sistema deve ser a soma das emergias dos fluxos de entrada primários
        # que cruzam a fronteira do sistema E que possuem UEV definido.
        # Neste exemplo, F3 e F5 são os fluxos de entrada primários.
        # A função criar_rede_simulada associa UEVs, mas aqui definimos manualmente em setUp.
        # No método executar do motor, a emergia total é a soma das emergias calculadas de *todos* os fluxos que são entradas primárias (origem is None).
        fluxos_entrada_primaria = [f for f in self.rede.lista_fluxos if f.origem is None]
        expected_emergia_total = sum(f.emergia_calculada for f in fluxos_entrada_primaria if f.emergia_calculada is not None) # Soma as emergias calculadas
        # Ou, usando os valores esperados que calculamos:
        expected_emergia_total_manual = expected_emergia_recurso1 + expected_emergia_servico1

        self.assertEqual(resultado.emergia_total_sistema, expected_emergia_total)
        self.assertEqual(resultado.emergia_total_sistema, expected_emergia_total_manual)


        # Verifica a transformidade do produto final (FPR1).
        # Transformidade = Emergia Total do Sistema / Quantidade Útil de Saída
        # Neste sistema simples, o único output útil é FPR1.
        quantidade_produto_final = self.f_produto.quantidade
        # Precisa verificar se o motor calculou a transformidade e a associou ao fluxo
        self.assertIsNotNone(self.f_produto.transformidade_calculada)

        # Calcula a transformidade esperada
        expected_transformidade_produto = resultado.emergia_total_sistema / quantidade_produto_final

        # Verifica a transformidade calculada no objeto Fluxo
        self.assertEqual(self.f_produto.transformidade_calculada, expected_transformidade_produto)

        # --- Verificações nos Índices ---
        # Para este sistema simples, calculamos o NEYR, ELR e ESI.
        # Precisamos simular o cálculo desses índices para verificar se o motor os calculou corretamente.
        # As fórmulas dos índices dependem da separação dos fluxos de entrada em Renováveis (R) e Não Renováveis (N)
        # e Entradas Compradas (F, para Feedback). O cálculo do motor deve lidar com isso.

        # Neste setup simples:
        # Recurso 1 (Recurso Primario) - Assumimos Não Renovável (N) para este exemplo simples
        # Serviço 1 (Serviço) - Assumimos Feedback/Comprado (F) para este exemplo simples
        # Se a função 'calcular_indices' do motor separar por tipos, o NEYR seria R/(N+F), ELR seria (N+F)/R, ESI seria ELR/NEYR.
        # Com nossos dados: R = 0 (assumindo), N = emergia_recurso1, F = emergia_servico1
        # total_entrada_N_F = expected_emergia_recurso1 + expected_emergia_servico1 = resultado.emergia_total_sistema
        # NEYR = 0 / (N+F) = 0 (se R=0) -> Isso pode não ser útil.
        # Vamos reformular o setup para ter pelo menos uma entrada Renovável.

    # Modifica o setup para incluir uma entrada Renovável para calcular índices significativos
    def setUp(self):
        """Configura objetos necessários para os testes de cálculo com entradas R e N."""
        self.rede = RedeProcessos()
        self.parametros = ParametrosCalculo()
        self.motor = MotorCalculoEmergetico()

        # --- Criação de uma Rede Simples com Entradas R e N ---
        # Sistema: Processo A (entrada de Recurso Renovável e Recurso Não Renovável) -> Fluxo Produto -> Sistema Exterior
        self.p_a = Processo(id="PA", nome="Processo A")
        self.rede.adicionar_processo(self.p_a)

        # Fluxo de entrada Renovável
        self.f_renovavel = Fluxo(id="FR", nome="Recurso Renovável", origem=None, destino=self.p_a, quantidade=20.0, unidade="unidadeR", tipo="Recurso Renovável")
        self.rede.adicionar_fluxo(self.f_renovavel)
        self.p_a.adicionar_entrada(self.f_renovavel)

        # Fluxo de entrada Não Renovável
        self.f_nao_renovavel = Fluxo(id="FN", nome="Recurso Não Renovável", origem=None, destino=self.p_a, quantidade=5.0, unidade="unidadeN", tipo="Recurso Não Renovável")
        self.rede.adicionar_fluxo(self.f_nao_renovavel)
        self.p_a.adicionar_entrada(self.f_nao_renovavel)

        # Fluxo de entrada de Serviço/Comprado (Feedback)
        self.f_feedback = Fluxo(id="FF", nome="Serviço Feedback", origem=None, destino=self.p_a, quantidade=10.0, unidade="unidadeF", tipo="Serviço")
        self.rede.adicionar_fluxo(self.f_feedback)
        self.p_a.adicionar_entrada(self.f_feedback)


        # Fluxo de saída (de PA para SistemaExterior) - Produto
        self.f_produto = Fluxo(id="FPR1", nome="Produto 1", origem=self.p_a, destino=None, quantidade=2.0, unidade="unidadeP", tipo="Produto")
        self.rede.adicionar_fluxo(self.f_produto)
        self.p_a.adicionar_saida(self.f_produto)

        # --- Configuração de Parâmetros para Cálculo ---
        # Define UEVs para os fluxos de entrada primários
        self.uev_renovavel = 1.0e3 # sej/unidadeR
        self.uev_nao_renovavel = 1.0e5 # sej/unidadeN
        self.uev_feedback = 2.0e6 # sej/unidadeF

        self.parametros.adicionar_uev("Recurso Renovável", self.uev_renovavel)
        self.parametros.adicionar_uev("Recurso Não Renovável", self.uev_nao_renovavel)
        self.parametros.adicionar_uev("Serviço", self.uev_feedback)

        # Define os índices a serem calculados
        self.parametros.indices_selecionados = ["NEYR", "ELR", "ESI"]

    # Testa a execução completa do cálculo emergético, incluindo a verificação dos índices.
    def test_execucao_calculo_com_indices(self):
        """Testa a execução completa do cálculo, incluindo índices."""
        # Executa o motor de cálculo
        resultado = self.motor.executar(self.rede, self.parametros)

        # Verifica se um objeto ResultadoAnalise foi retornado
        self.assertIsInstance(resultado, ResultadoAnalise)

        # --- Verificações nos Cálculos de Emergia dos Fluxos e Total ---

        # Associa os UEVs aos fluxos de entrada primários no setup ou espera que o motor faça isso
        # No setup, definimos os UEVs nos parâmetros, mas o motor precisa usá-los para calcular a emergia do fluxo.
        # O método executar do motor deve fazer essa associação e cálculo.
        # Vamos recalcular os valores esperados com base nos UEVs do setup.
        expected_emergia_renovavel = self.f_renovavel.quantidade * self.uev_renovavel
        expected_emergia_nao_renovavel = self.f_nao_renovavel.quantidade * self.uev_nao_renovavel
        expected_emergia_feedback = self.f_feedback.quantidade * self.uev_feedback

        # Verifica a emergia calculada nos objetos Fluxo (após a execução do motor)
        self.assertAlmostEqual(self.f_renovavel.emergia_calculada, expected_emergia_renovavel, places=9)
        self.assertAlmostEqual(self.f_nao_renovavel.emergia_calculada, expected_emergia_nao_renovavel, places=9)
        self.assertAlmostEqual(self.f_feedback.emergia_calculada, expected_emergia_feedback, places=9)

        # Emergia total do sistema (soma das emergias dos fluxos de entrada primários R, N, F)
        expected_emergia_total = expected_emergia_renovavel + expected_emergia_nao_renovavel + expected_emergia_feedback
        self.assertAlmostEqual(resultado.emergia_total_sistema, expected_emergia_total, places=9)

        # Transformidade do produto final
        expected_transformidade_produto = resultado.emergia_total_sistema / self.f_produto.quantidade
        self.assertIsNotNone(self.f_produto.transformidade_calculada)
        self.assertAlmostEqual(self.f_produto.transformidade_calculada, expected_transformidade_produto, places=9)

        # --- Verificações nos Índices Calculados ---
        # O resultado.tabela_indices deve conter os valores calculados.
        self.assertIsNotNone(resultado.tabela_indices)
        # resultado.tabela_indices é um MockDataTable ou similar, vamos acessar os dados simulados
        indices_calculados_data = resultado.get_tabela_indices().data if hasattr(resultado.get_tabela_indices(), 'data') else []
        indices_dict = {item['Índice']: item['Valor'] for item in indices_calculados_data}

        # Calcula os valores esperados dos índices
        # NEYR (Net Emergy Yield Ratio) = Output Emergy / Feedback Emergy = (R + N + F) / F
        # Se houver co-produtos úteis, a lógica seria diferente, mas neste caso simples, a emergia total é o output.
        # NEYR = (Emergia R + Emergia N + Emergia F) / Emergia F
        expected_neyr = expected_emergia_total / expected_emergia_feedback if expected_emergia_feedback > 0 else float('inf')

        # ELR (Environmental Loading Ratio) = (Non-renewable Emergy + Feedback Emergy) / Renewable Emergy
        # ELR = (Emergia N + Emergia F) / Emergia R
        expected_elr = (expected_emergia_nao_renovavel + expected_emergia_feedback) / expected_emergia_renovavel if expected_emergia_renovavel > 0 else float('inf')

        # ESI (Environmental Sustainability Index) = NEYR / ELR
        expected_esi = expected_neyr / expected_elr if expected_elr > 0 else float('inf')

        # Verifica se os índices esperados estão na tabela de resultados e se os valores estão próximos
        self.assertIn("NEYR", indices_dict)
        self.assertIn("ELR", indices_dict)
        self.assertIn("ESI", indices_dict)

        self.assertAlmostEqual(indices_dict["NEYR"], expected_neyr, places=9)
        self.assertAlmostEqual(indices_dict["ELR"], expected_elr, places=9)
        self.assertAlmostEqual(indices_dict["ESI"], expected_esi, places=9)


# Teste para o fluxo completo, simulando a interação do Analista Emergético através das classes.
# Este teste é mais complexo e pode envolver mocking da InterfaceUsuario ou
# simular chamadas que a InterfaceUsuario faria.
class TestFluxoCompletoAnalise(unittest.TestCase):
    """
    Testa um fluxo de trabalho completo simulado: importar LCI, definir parâmetros,
    executar cálculo e obter resultados, usando a estrutura do ProjetoAnalise.
    """
    def setUp(self):
        """Configura mocks e dados para simular um fluxo de trabalho."""
        # Mocka a BaseDadosLCI para controlar a importação
        # Usaremos o mock_open para simular o arquivo CSV
        self._patch_open = patch('builtins.open', new_callable=mock_open, read_data=LCI_DATA_CSV_EXEMPLO)
        self.mock_file_open = self._patch_open.start()

        # Mocka os.path.exists para simular a existência do arquivo
        self._patch_exists = patch('os.path.exists', return_value=True)
        self.mock_exists = self._patch_exists.start()

        # Mocka o csv.reader que BaseDadosLCI usa
        self._patch_csv_reader = patch('csv.reader')
        self.mock_csv_reader = self._patch_csv_reader.start()
        # Configura o mock_csv_reader para retornar os dados do CSV de exemplo
        self.mock_csv_reader.return_value = [row.split(',') for row in LCI_DATA_CSV_EXEMPLO.strip().split('\n')]


        # Mocka o MotorCalculoEmergetico para controlar o resultado do cálculo
        self._patch_motor_executar = patch('emergy_insight.modelo.motor_calculo.MotorCalculoEmergetico.executar')
        self.mock_motor_executar = self._patch_motor_executar.start()
        # Define o que o mock do método executar deve retornar
        self.mock_resultado = ResultadoAnalise(12345.0, None, None) # Resultado mockado
        self.mock_motor_executar.return_value = self.mock_resultado


        # Cria uma instância de ProjetoAnalise
        self.projeto = ProjetoAnalise.criar_novo("Projeto Fluxo Teste", "Teste do fluxo completo")


    def tearDown(self):
        """Limpa os mocks após cada teste."""
        self._patch_open.stop()
        self._patch_exists.stop()
        self._patch_csv_reader.stop()
        self._patch_motor_executar.stop()


    # Testa o fluxo simulado de importar dados, definir parâmetros e executar o cálculo.
    def test_fluxo_importar_parametros_calcular(self):
        """Simula o fluxo de importação -> parâmetros -> cálculo."""
        # 1. Importar Dados LCI
        base_lci = BaseDadosLCI(tipo="CSV", conexao_info="/caminho/fake/lci.csv")
        # Cria a rede que será populada pela importação
        rede_do_projeto = RedeProcessos()

        # Chama o método de importação da BaseDadosLCI, passando a rede do projeto
        importacao_sucesso = base_lci.importar_para_rede(rede_do_projeto)
        self.assertTrue(importacao_sucesso, "A importação LCI falhou.")
        # Associa a rede populada ao projeto
        self.projeto.associar_rede(rede_do_projeto)
        self.assertEqual(self.projeto.status, "Rede Associada")
        self.assertIsNotNone(self.projeto.rede_processos)
        self.assertGreater(len(self.projeto.rede_processos.lista_processos), 0) # Verifica se a rede foi populada

        # 2. Definir Parâmetros de Cálculo
        parametros_do_projeto = ParametrosCalculo()
        parametros_do_projeto.set_fronteira("Fronteira Teste")
        parametros_do_projeto.adicionar_uev("Recurso Primario", 1e5)
        parametros_do_projeto.indices_selecionados = ["NEYR"]
        # Associa os parâmetros ao projeto
        self.projeto.associar_parametros(parametros_do_projeto)
        self.assertIsNotNone(self.projeto.parametros_calculo)


        # 3. Executar Cálculo Emergético
        motor_calculo = MotorCalculoEmergetico()
        # Chama o método executar no motor, usando a rede e os parâmetros do projeto
        # O mock configurado em setUp irá interceptar esta chamada e retornar self.mock_resultado
        resultado_calculado = motor_calculo.executar(self.projeto.rede_processos, self.projeto.parametros_calculo)

        # Verifica se o método executar do motor foi chamado com os argumentos corretos
        self.mock_motor_executar.assert_called_once_with(self.projeto.rede_processos, self.projeto.parametros_calculo)

        # Associa o resultado calculado (retornado pelo mock) ao projeto
        self.projeto.associar_resultados(resultado_calculado)
        self.assertEqual(self.projeto.status, "Resultados Calculados")
        self.assertIsNotNone(self.projeto.resultado)
        self.assertEqual(self.projeto.resultado, self.mock_resultado) # Verifica se o resultado associado é o mock

        # Pós-condição verificada: Projeto agora tem Rede, Parametros e Resultados.


    # Teste para o fluxo completo, incluindo salvamento e carregamento.
    @patch('emergy_insight.modelo.projeto.ProjetoAnalise.salvar') # Mocka o método salvar
    @patch('emergy_insight.modelo.projeto.ProjetoAnalise.abrir') # Mocka o método abrir
    def test_fluxo_completo_salvar_carregar(self, mock_projeto_abrir, mock_projeto_salvar):
        """Testa o fluxo completo incluindo salvamento e carregamento do projeto."""
        # Prepara um projeto com alguns dados associados (mocks ou reais)
        self.projeto.associar_rede(RedeProcessos()) # Rede dummy
        self.projeto.associar_parametros(ParametrosCalculo()) # Parametros dummy
        self.projeto.associar_resultados(ResultadoAnalise(1000.0, None, None)) # Resultado dummy
        self.projeto.caminho_arquivo = "/caminho/fake/projeto_salvo.ei"
        self.projeto.status = "Pronto para Salvar"

        # Simula o salvamento (o mock_projeto_salvar apenas verifica a chamada)
        self.projeto.salvar()
        mock_projeto_salvar.assert_called_once()
        # Nota: O status 'Salvo' é definido DENTRO do método real salvar.
        # Como estamos mockando, ele não será atualizado automaticamente,
        # a menos que o mock simule esse comportamento, ou testemos isso
        # em um teste unitário do ProjetoAnalise. Aqui, focamos na integração
        # da chamada salvar/abrir.

        # Simula a abertura do projeto salvo
        # Configura o retorno do mock_projeto_abrir para simular o projeto carregado
        projeto_carregado_mock = ProjetoAnalise.criar_novo("Projeto Carregado Mock", "Desc Carregada")
        projeto_carregado_mock.caminho_arquivo = self.projeto.caminho_arquivo
        projeto_carregado_mock.associar_rede(RedeProcessos()) # Rede simulada carregada
        projeto_carregado_mock.associar_parametros(ParametrosCalculo()) # Parametros simulados carregados
        projeto_carregado_mock.associar_resultados(ResultadoAnalise(1000.0, None, None)) # Resultados simulados carregados
        projeto_carregado_mock.status = "Carregado" # Status que viria do arquivo

        mock_projeto_abrir.return_value = projeto_carregado_mock

        # Chama o método de abertura
        caminho_para_abrir = "/caminho/fake/projeto_salvo.ei"
        projeto_carregado = ProjetoAnalise.abrir(caminho_para_abrir)

        # Verifica se o método abrir foi chamado com o caminho correto
        mock_projeto_abrir.assert_called_once_with(caminho_para_abrir)

        # Verifica se o objeto retornado pelo mock de abrir é o que esperamos
        self.assertIsInstance(projeto_carregado, ProjetoAnalise)
        self.assertEqual(projeto_carregado.nome, "Projeto Carregado Mock")
        self.assertEqual(projeto_carregado.caminho_arquivo, caminho_para_abrir)
        self.assertEqual(projeto_carregado.status, "Carregado")
        self.assertIsNotNone(projeto_carregado.rede_processos)
        self.assertIsNotNone(projeto_carregado.parametros_calculo)
        self.assertIsNotNone(projeto_carregado.resultado)
        self.assertEqual(projeto_carregado.resultado.emergia_total_sistema, 1000.0)


if __name__ == '__main__':
    # Para rodar todos os testes de integração
    unittest.main(argv=['first-arg-is-ignored'], exit=False)