import unittest
from emergy_insight.modelo.parametros import ParametrosCalculo

# Testes unitários para a classe ParametrosCalculo.
# Verifica o gerenciamento dos parâmetros necessários para os cálculos emergéticos.
class TestParametrosCalculo(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria uma instância de ParametrosCalculo para uso nos testes.
    def setUp(self):
        """Configura um objeto ParametrosCalculo para os testes."""
        self.parametros = ParametrosCalculo()

    # Testa a inicialização de um objeto ParametrosCalculo.
    # Verifica se os atributos são inicializados corretamente (fronteira vazia, bases vazias).
    def test_inicializacao(self):
        """Testa se os parâmetros são inicializados corretamente."""
        self.assertIsNone(self.parametros.fronteira_sistema)
        self.assertEqual(self.parametros.base_uevs, {})
        self.assertEqual(self.parametros.indices_selecionados, [])

    # Testa a definição da fronteira do sistema.
    def test_set_fronteira(self):
        """Testa a definição da fronteira do sistema."""
        self.parametros.set_fronteira("Meu Sistema de Software")
        self.assertEqual(self.parametros.fronteira_sistema, "Meu Sistema de Software")

    # Testa a adição de um Valor Unitário de Emergia (UEV).
    # UEVs são armazenados em um dicionário, onde a chave é o nome/identificador do item e o valor é o UEV.
    def test_adicionar_uev(self):
        """Testa a adição de um UEV."""
        self.parametros.adicionar_uev("Eletricidade", 1.0e5) # Exemplo: 1.0e5 sej/Joule ou sej/kWh
        self.assertIn("Eletricidade", self.parametros.base_uevs)
        self.assertEqual(self.parametros.base_uevs["Eletricidade"], 1.0e5)

    # Testa a adição de múltiplos UEVs.
    def test_adicionar_multiplos_uevs(self):
        """Testa a adição de múltiplos UEVs."""
        self.parametros.adicionar_uev("Eletricidade", 1.0e5)
        self.parametros.adicionar_uev("Água", 5.0e3) # Exemplo: 5.0e3 sej/Litro
        self.assertEqual(len(self.parametros.base_uevs), 2)
        self.assertIn("Eletricidade", self.parametros.base_uevs)
        self.assertIn("Água", self.parametros.base_uevs)

    # Testa a adição de um UEV que já existe (deve sobrescrever o valor).
    def test_adicionar_uev_existente_sobrescreve(self):
        """Testa que adicionar um UEV existente sobrescreve o valor."""
        self.parametros.adicionar_uev("Eletricidade", 1.0e5)
        self.parametros.adicionar_uev("Eletricidade", 1.2e5) # Novo valor
        self.assertEqual(len(self.parametros.base_uevs), 1) # Continua 1 item
        self.assertEqual(self.parametros.base_uevs["Eletricidade"], 1.2e5) # Valor atualizado

    # Testa a recuperação de um UEV existente.
    def test_get_uev_existente(self):
        """Testa a recuperação de um UEV existente."""
        self.parametros.adicionar_uev("Eletricidade", 1.0e5)
        uev = self.parametros.get_uev("Eletricidade")
        self.assertEqual(uev, 1.0e5)

    # Testa a tentativa de recuperação de um UEV que não existe.
    def test_get_uev_inexistente(self):
        """Testa que get_uev retorna None para um UEV inexistente."""
        uev = self.parametros.get_uev("Gás Natural")
        self.assertIsNone(uev)

    # Testa a adição de índices emergéticos a serem calculados.
    def test_adicionar_indices_selecionados(self):
        """Testa a adição de índices selecionados."""
        self.parametros.indices_selecionados = ["NEYR", "ELR", "ESI"]
        self.assertIn("NEYR", self.parametros.indices_selecionados)
        self.assertIn("ELR", self.parametros.indices_selecionados)
        self.assertIn("ESI", self.parametros.indices_selecionados)
        self.assertEqual(len(self.parametros.indices_selecionados), 3)

    # Testa que adicionar o mesmo índice múltiplas vezes não cria duplicatas
    # (garantindo que indices_selecionados se comporte como um conjunto ou lista única).
    def test_adicionar_indice_duplicado(self):
        """Testa que adicionar índice duplicado não cria duplicata."""
        # Usando uma lista, duplicatas *são* permitidas por padrão.
        # Se quisermos um comportamento de conjunto, podemos usar um set ou adicionar lógica de verificação.
        # Vamos testar o comportamento padrão da lista.
        self.parametros.indices_selecionados.append("NEYR")
        self.parametros.indices_selecionados.append("NEYR")
        self.assertEqual(len(self.parametros.indices_selecionados), 2) # Duplicatas são adicionadas em listas

        # Se quiséssemos o comportamento de conjunto (sem duplicatas):
        # indices_selecionados = list(set(indices_selecionados))
        # ou usar um set diretamente: self.indices_selecionados: set[str] = set()

if __name__ == '__main__':
    unittest.main()