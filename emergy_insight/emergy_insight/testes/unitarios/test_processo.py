import unittest
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# Testes unitários para a classe Processo.
# Verifica se a classe Processo funciona corretamente em isolamento.
class TestProcesso(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria instâncias básicas de Processo e Fluxo para uso nos testes.
    def setUp(self):
        """Configura um processo e fluxos de exemplo para os testes."""
        self.processo_exemplo = Processo(id="P1", nome="Processo Exemplo", descricao="Um processo para testes")
        self.fluxo_entrada = Fluxo(id="F1", nome="Entrada Exemplo", quantidade=10.0, unidade="kg", tipo="Material")
        self.fluxo_saida = Fluxo(id="F2", nome="Saída Exemplo", quantidade=5.0, unidade="produto", tipo="Produto")

    # Testa a inicialização de um objeto Processo.
    # Garante que os atributos são definidos corretamente no construtor.
    def test_inicializacao(self):
        """Testa se o processo é inicializado corretamente."""
        self.assertEqual(self.processo_exemplo.id, "P1")
        self.assertEqual(self.processo_exemplo.nome, "Processo Exemplo")
        self.assertEqual(self.processo_exemplo.descricao, "Um processo para testes")
        self.assertEqual(self.processo_exemplo.entradas, [])
        self.assertEqual(self.processo_exemplo.saidas, [])

    # Testa a adição de um fluxo como entrada do processo.
    # Verifica se o fluxo é adicionado à lista de entradas.
    def test_adicionar_entrada(self):
        """Testa a adição de um fluxo como entrada."""
        self.processo_exemplo.adicionar_entrada(self.fluxo_entrada)
        self.assertIn(self.fluxo_entrada, self.processo_exemplo.entradas)
        self.assertEqual(len(self.processo_exemplo.entradas), 1)

    # Testa a adição de um fluxo como saída do processo.
    # Verifica se o fluxo é adicionado à lista de saídas.
    def test_adicionar_saida(self):
        """Testa a adição de um fluxo como saída."""
        self.processo_exemplo.adicionar_saida(self.fluxo_saida)
        self.assertIn(self.fluxo_saida, self.processo_exemplo.saidas)
        self.assertEqual(len(self.processo_exemplo.saidas), 1)

    # Testa a adição de múltiplos fluxos como entradas.
    def test_adicionar_multiplas_entradas(self):
        """Testa a adição de múltiplos fluxos como entradas."""
        fluxo_entrada_2 = Fluxo(id="F3", nome="Entrada 2", quantidade=20.0, unidade="litro", tipo="Material")
        self.processo_exemplo.adicionar_entrada(self.fluxo_entrada)
        self.processo_exemplo.adicionar_entrada(fluxo_entrada_2)
        self.assertEqual(len(self.processo_exemplo.entradas), 2)
        self.assertIn(self.fluxo_entrada, self.processo_exemplo.entradas)
        self.assertIn(fluxo_entrada_2, self.processo_exemplo.entradas)

    # Testa a adição de múltiplos fluxos como saídas.
    def test_adicionar_multiplas_saidas(self):
        """Testa a adição de múltiplos fluxos como saídas."""
        fluxo_saida_2 = Fluxo(id="F4", nome="Saída 2", quantidade=1.0, unidade="residuo", tipo="Resíduo")
        self.processo_exemplo.adicionar_saida(self.fluxo_saida)
        self.processo_exemplo.adicionar_saida(fluxo_saida_2)
        self.assertEqual(len(self.processo_exemplo.saidas), 2)
        self.assertIn(self.fluxo_saida, self.processo_exemplo.saidas)
        self.assertIn(fluxo_saida_2, self.processo_exemplo.saidas)

if __name__ == '__main__':
    unittest.main()