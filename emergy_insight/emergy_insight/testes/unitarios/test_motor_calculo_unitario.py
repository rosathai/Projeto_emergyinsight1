import unittest
from emergy_insight.modelo.motor_calculo import MotorCalculoEmergetico
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo
from emergy_insight.modelo.resultado import ResultadoAnalise
from typing import Dict # Importa Dict

# Testes unitários específicos para os métodos de cálculo da classe MotorCalculoEmergetico.
# Focam na lógica de cálculo individual (emergia de fluxo, transformidade, índices).
class TestMotorCalculoUnitario(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria uma instância de MotorCalculoEmergetico e dados básicos (rede, parâmetros)
    # para simular o ambiente de cálculo.
    def setUp(self):
        """Configura o motor de cálculo e dados de exemplo para os testes."""
        self.motor = MotorCalculoEmergetico()
        self.rede = RedeProcessos()
        self.parametros = ParametrosCalculo()

        # Configura parâmetros de exemplo
        self.parametros.adicionar_uev("RecursoA", 1.0e3) # Ex: sej/unidadeA
        self.parametros.adicionar_uev("ServicoB", 5.0e4) # Ex: sej/unidadeB (como horas de trabalho)
        self.parametros.adicionar_uev("Eletricidade", 1.0e5) # Ex: sej/kWh
        self.parametros.indices_selecionados = ["NEYR", "ELR", "ESI"]

        # Cria uma rede simples (Processo P1 com entradas e saídas)
        self.p1 = Processo(id="P1", nome="Processo Principal")
        self.rede.adicionar_processo(self.p1)

        # Fluxos de entrada (do sistema exterior para P1)
        self.fluxo_recurso_a = Fluxo(id="FA", nome="Recurso A", origem=None, destino=self.p1, quantidade=10.0, unidade="unidadeA", tipo="Material")
        self.fluxo_servico_b = Fluxo(id="FB", nome="Serviço B", origem=None, destino=self.p1, quantidade=2.0, unidade="unidadeB", tipo="Serviço")
        self.fluxo_eletricidade = Fluxo(id="FE", nome="Eletricidade", origem=None, destino=self.p1, quantidade=100.0, unidade="kWh", tipo="Energia")
        # Adiciona os fluxos de entrada à rede e ao processo P1
        self.rede.adicionar_fluxo(self.fluxo_recurso_a)
        self.rede.adicionar_fluxo(self.fluxo_servico_b)
        self.rede.adicionar_fluxo(self.fluxo_eletricidade)
        self.p1.adicionar_entrada(self.fluxo_recurso_a)
        self.p1.adicionar_entrada(self.fluxo_servico_b)
        self.p1.adicionar_entrada(self.fluxo_eletricidade)

        # Fluxo de saída (de P1 para o sistema exterior) - Produto principal
        self.fluxo_produto_principal = Fluxo(id="FP", nome="Produto Principal", origem=self.p1, destino=None, quantidade=1.0, unidade="produto", tipo="Produto")
        # Adiciona o fluxo de saída à rede e ao processo P1
        self.rede.adicionar_fluxo(self.fluxo_produto_principal)
        self.p1.adicionar_saida(self.fluxo_produto_principal)

        # Fluxo de saída (de P1 para outro processo - P2) - Coproduto/resíduo
        self.p2 = Processo(id="P2", nome="Processo Secundário")
        self.rede.adicionar_processo(self.p2)
        self.fluxo_coproduto = Fluxo(id="FC", nome="Coproduto C", origem=self.p1, destino=self.p2, quantidade=5.0, unidade="unidadeC", tipo="Material")
         # Adiciona o fluxo coproduto à rede e associa nos processos
        self.rede.adicionar_fluxo(self.fluxo_coproduto)
        self.p1.adicionar_saida(self.fluxo_coproduto)
        self.p2.adicionar_entrada(self.fluxo_coproduto)


    # Testa o cálculo de emergia para um fluxo de entrada primário.
    # Emergia = Quantidade * UEV_associado
    def test_calcular_emergia_fluxo_entrada_primario(self):
        """Testa o cálculo de emergia para um fluxo de entrada primário."""
        # Associa os UEVs aos fluxos de entrada (isso seria feito no motor durante a execução)
        self.fluxo_recurso_a.uev_associado = self.parametros.get_uev("RecursoA")
        self.fluxo_servico_b.uev_associado = self.parametros.get_uev("ServicoB")
        self.fluxo_eletricidade.uev_associado = self.parametros.get_uev("Eletricidade")

        # Calcula a emergia de cada fluxo usando o método unitário do motor
        emergia_a = self.motor.calcular_emergia_fluxo(self.fluxo_recurso_a)
        emergia_b = self.motor.calcular_emergia_fluxo(self.fluxo_servico_b)
        emergia_eletricidade = self.motor.calcular_emergia_fluxo(self.fluxo_eletricidade)

        # Verifica os resultados esperados
        expected_emergia_a = 10.0 * 1.0e3 # Quantidade * UEV
        expected_emergia_b = 2.0 * 5.0e4
        expected_emergia_eletricidade = 100.0 * 1.0e5

        self.assertEqual(emergia_a, expected_emergia_a)
        self.assertEqual(emergia_b, expected_emergia_b)
        self.assertEqual(emergia_eletricidade, expected_emergia_eletricidade)

    # Testa