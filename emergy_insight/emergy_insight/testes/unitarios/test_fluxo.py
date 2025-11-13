import unittest
from emergy_insight.modelo.fluxo import Fluxo
from emergy_insight.modelo.processo import Processo

# Testes unitários para a classe Fluxo.
# Verifica se a classe Fluxo funciona corretamente em isolamento.
class TestFluxo(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria instâncias básicas de Fluxo e Processo para uso nos testes.
    def setUp(self):
        """Configura um fluxo e processos de exemplo para os testes."""
        self.processo_origem = Processo(id="PO", nome="Processo Origem")
        self.processo_destino = Processo(id="PD", nome="Processo Destino")
        self.fluxo_exemplo = Fluxo(
            id="F1",
            nome="Fluxo Exemplo",
            origem=self.processo_origem,
            destino=self.processo_destino,
            quantidade=100.0,
            unidade="unidades",
            tipo="Material"
        )

    # Testa a inicialização de um objeto Fluxo.
    # Garante que os atributos são definidos corretamente no construtor.
    def test_inicializacao(self):
        """Testa se o fluxo é inicializado corretamente."""
        self.assertEqual(self.fluxo_exemplo.id, "F1")
        self.assertEqual(self.fluxo_exemplo.nome, "Fluxo Exemplo")
        self.assertEqual(self.fluxo_exemplo.origem, self.processo_origem)
        self.assertEqual(self.fluxo_exemplo.destino, self.processo_destino)
        self.assertEqual(self.fluxo_exemplo.quantidade, 100.0)
        self.assertEqual(self.fluxo_exemplo.unidade, "unidades")
        self.assertEqual(self.fluxo_exemplo.tipo, "Material")
        self.assertIsNone(self.fluxo_exemplo.emergia_calculada) # Inicialmente None
        self.assertIsNone(self.fluxo_exemplo.transformidade_calculada) # Inicialmente None
        self.assertIsNone(self.fluxo_exemplo.uev_associado) # Inicialmente None

    # Testa a inicialização de um Fluxo sem origem e destino definidos inicialmente.
    def test_inicializacao_sem_origem_destino(self):
        """Testa a inicialização sem origem e destino."""
        fluxo = Fluxo(id="F2", nome="Fluxo sem conexao", quantidade=50.0, unidade="J", tipo="Energia")
        self.assertIsNone(fluxo.origem)
        self.assertIsNone(fluxo.destino)

    # Testa a associação da origem do fluxo.
    # Verifica se o atributo origem é definido corretamente.
    def test_associar_origem(self):
        """Testa a associação da origem do fluxo."""
        novo_processo_origem = Processo(id="NPO", nome="Novo Processo Origem")
        self.fluxo_exemplo.associar_origem(novo_processo_origem)
        self.assertEqual(self.fluxo_exemplo.origem, novo_processo_origem)

    # Testa a associação do destino do fluxo.
    # Verifica se o atributo destino é definido corretamente.
    def test_associar_destino(self):
        """Testa a associação do destino do fluxo."""
        novo_processo_destino = Processo(id="NPD", nome="Novo Processo Destino")
        self.fluxo_exemplo.associar_destino(novo_processo_destino)
        self.assertEqual(self.fluxo_exemplo.destino, novo_processo_destino)

    # Testa a definição do valor de emergia calculada.
    # Verifica se o atributo emergia_calculada é definido corretamente.
    def test_set_emergia(self):
        """Testa a definição da emergia calculada."""
        self.fluxo_exemplo.set_emergia(1.23e15) # Exemplo de valor de emergia
        self.assertEqual(self.fluxo_exemplo.emergia_calculada, 1.23e15)

    # Testa a definição do valor de transformidade calculada.
    # Verifica se o atributo transformidade_calculada é definido corretamente.
    def test_set_transformidade(self):
        """Testa a definição da transformidade calculada."""
        self.fluxo_exemplo.set_transformidade(5.67e4) # Exemplo de valor de transformidade
        self.assertEqual(self.fluxo_exemplo.transformidade_calculada, 5.67e4)

    # Testa a associação de um UEV ao fluxo.
    # Verifica se o atributo uev_associado é definido corretamente.
    def test_associar_uev(self):
        """Testa a associação de um UEV ao fluxo."""
        self.fluxo_exemplo.uev_associado = 9.87e3 # UEV associado
        self.assertEqual(self.fluxo_exemplo.uev_associado, 9.87e3)

if __name__ == '__main__':
    unittest.main()