import unittest
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# Testes unitários para a classe RedeProcessos.
# Verifica o gerenciamento de processos e fluxos na rede.
class TestRedeProcessos(unittest.TestCase):

    # Método de configuração executado antes de cada método de teste.
    # Cria uma RedeProcessos e alguns Processos/Fluxos para uso nos testes.
    def setUp(self):
        """Configura uma rede de processos e elementos de exemplo."""
        self.rede = RedeProcessos()
        self.processo1 = Processo(id="P1", nome="Processo 1")
        self.processo2 = Processo(id="P2", nome="Processo 2")
        self.processo3 = Processo(id="P3", nome="Processo 3")
        self.fluxo1 = Fluxo(id="F1", nome="Fluxo 1-2", origem=self.processo1, destino=self.processo2, quantidade=10, unidade="kg", tipo="Material")
        self.fluxo2 = Fluxo(id="F2", nome="Fluxo 2-3", origem=self.processo2, destino=self.processo3, quantidade=5, unidade="J", tipo="Energia")
        # Adiciona os fluxos aos processos correspondentes
        self.processo1.adicionar_saida(self.fluxo1)
        self.processo2.adicionar_entrada(self.fluxo1)
        self.processo2.adicionar_saida(self.fluxo2)
        self.processo3.adicionar_entrada(self.fluxo2)


    # Testa a inicialização de uma RedeProcessos vazia.
    def test_inicializacao(self):
        """Testa se a rede é inicializada vazia."""
        self.assertEqual(len(self.rede.lista_processos), 0)
        self.assertEqual(len(self.rede.lista_fluxos), 0)

    # Testa a adição de um processo à rede.
    def test_adicionar_processo(self):
        """Testa a adição de um processo."""
        self.rede.adicionar_processo(self.processo1)
        self.assertIn(self.processo1, self.rede.lista_processos)
        self.assertEqual(len(self.rede.lista_processos), 1)

    # Testa a adição de múltiplos processos à rede.
    def test_adicionar_multiplos_processos(self):
        """Testa a adição de múltiplos processos."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_processo(self.processo3)
        self.assertEqual(len(self.rede.lista_processos), 3)
        self.assertIn(self.processo1, self.rede.lista_processos)
        self.assertIn(self.processo2, self.rede.lista_processos)
        self.assertIn(self.processo3, self.rede.lista_processos)

    # Testa que adicionar o mesmo processo múltiplas vezes não cria duplicatas.
    def test_adicionar_processo_duplicado(self):
        """Testa que adicionar um processo duplicado não o adiciona novamente."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo1) # Adiciona novamente
        self.assertEqual(len(self.rede.lista_processos), 1)

    # Testa a remoção de um processo da rede.
    def test_remover_processo(self):
        """Testa a remoção de um processo."""
        self.rede.adicionar_processo(self.processo1)
        self.assertIn(self.processo1, self.rede.lista_processos)
        self.rede.remover_processo(self.processo1)
        self.assertNotIn(self.processo1, self.rede.lista_processos)
        self.assertEqual(len(self.rede.lista_processos), 0)

    # Testa a remoção de um processo que não existe na rede.
    def test_remover_processo_inexistente(self):
        """Testa que remover um processo inexistente não causa erro."""
        processo_inexistente = Processo(id="PX", nome="Inexistente")
        self.rede.adicionar_processo(self.processo1)
        initial_count = len(self.rede.lista_processos)
        self.rede.remover_processo(processo_inexistente)
        self.assertEqual(len(self.rede.lista_processos), initial_count) # A contagem não deve mudar

    # Testa a adição de um fluxo à rede.
    def test_adicionar_fluxo(self):
        """Testa a adição de um fluxo."""
        # Para adicionar um fluxo, seus processos de origem e destino devem estar na rede
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        self.assertIn(self.fluxo1, self.rede.lista_fluxos)
        self.assertEqual(len(self.rede.lista_fluxos), 1)

    # Testa a adição de múltiplos fluxos à rede.
    def test_adicionar_multiplos_fluxos(self):
        """Testa a adição de múltiplos fluxos."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_processo(self.processo3)
        self.rede.adicionar_fluxo(self.fluxo1)
        self.rede.adicionar_fluxo(self.fluxo2)
        self.assertEqual(len(self.rede.lista_fluxos), 2)
        self.assertIn(self.fluxo1, self.rede.lista_fluxos)
        self.assertIn(self.fluxo2, self.rede.lista_fluxos)

    # Testa que adicionar o mesmo fluxo múltiplas vezes não cria duplicatas.
    def test_adicionar_fluxo_duplicado(self):
        """Testa que adicionar um fluxo duplicado não o adiciona novamente."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        self.rede.adicionar_fluxo(self.fluxo1) # Adiciona novamente
        self.assertEqual(len(self.rede.lista_fluxos), 1)

    # Testa a remoção de um fluxo da rede.
    def test_remover_fluxo(self):
        """Testa a remoção de um fluxo."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        self.assertIn(self.fluxo1, self.rede.lista_fluxos)
        self.rede.remover_fluxo(self.fluxo1)
        self.assertNotIn(self.fluxo1, self.rede.lista_fluxos)
        self.assertEqual(len(self.rede.lista_fluxos), 0)

    # Testa a remoção de um fluxo que não existe na rede.
    def test_remover_fluxo_inexistente(self):
        """Testa que remover um fluxo inexistente não causa erro."""
        fluxo_inexistente = Fluxo(id="FX", nome="Inexistente", quantidade=1, unidade="u", tipo="Tipo")
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        initial_count = len(self.rede.lista_fluxos)
        self.rede.remover_fluxo(fluxo_inexistente)
        self.assertEqual(len(self.rede.lista_fluxos), initial_count) # A contagem não deve mudar

    # Testa a recuperação de um processo pelo seu ID.
    def test_get_processo_por_id_existente(self):
        """Testa a recuperação de um processo existente pelo ID."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        processo_encontrado = self.rede.get_processo_por_id("P1")
        self.assertEqual(processo_encontrado, self.processo1)

    # Testa a tentativa de recuperação de um processo com ID inexistente.
    def test_get_processo_por_id_inexistente(self):
        """Testa que get_processo_por_id retorna None para ID inexistente."""
        self.rede.adicionar_processo(self.processo1)
        processo_encontrado = self.rede.get_processo_por_id("P99")
        self.assertIsNone(processo_encontrado)

    # Testa a recuperação de um fluxo pelo seu ID.
    def test_get_fluxo_por_id_existente(self):
        """Testa a recuperação de um fluxo existente pelo ID."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        fluxo_encontrado = self.rede.get_fluxo_por_id("F1")
        self.assertEqual(fluxo_encontrado, self.fluxo1)

    # Testa a tentativa de recuperação de um fluxo com ID inexistente.
    def test_get_fluxo_por_id_inexistente(self):
        """Testa que get_fluxo_por_id retorna None para ID inexistente."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(self.fluxo1)
        fluxo_encontrado = self.rede.get_fluxo_por_id("F99")
        self.assertIsNone(fluxo_encontrado)

    # Testa a validação de conectividade para uma rede bem formada.
    def test_validar_conectividade_valida(self):
        """Testa a validação de conectividade para uma rede válida."""
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_processo(self.processo3)
        self.rede.adicionar_fluxo(self.fluxo1)
        self.rede.adicionar_fluxo(self.fluxo2)
        self.assertTrue(self.rede.validar_conectividade())

    # Testa a validação de conectividade quando um fluxo tem origem não na rede.
    def test_validar_conectividade_fluxo_origem_invalida(self):
        """Testa a validação de conectividade com fluxo de origem inválida."""
        processo_fora = Processo(id="P_fora", nome="Processo Fora")
        fluxo_invalido = Fluxo(id="FI", nome="Fluxo Inválido", origem=processo_fora, destino=self.processo1, quantidade=1, unidade="u", tipo="Tipo")
        self.rede.adicionar_processo(self.processo1)
        self.rede.adicionar_processo(self.processo2) # Adiciona o processo de destino
        self.rede.adicionar_fluxo(fluxo_invalido) # Adiciona o fluxo inválido
        self.processo1.adicionar_entrada(fluxo_invalido) # Garante que o fluxo está na entrada do destino
        self.assertFalse(self.rede.validar_conectividade())

    # Testa a validação de conectividade quando um fluxo tem destino não na rede.
    def test_validar_conectividade_fluxo_destino_invalida(self):
        """Testa a validação de conectividade com fluxo de destino inválida."""
        processo_fora = Processo(id="P_fora", nome="Processo Fora")
        fluxo_invalido = Fluxo(id="FI", nome="Fluxo Inválido", origem=self.processo1, destino=processo_fora, quantidade=1, unidade="u", tipo="Tipo")
        self.rede.adicionar_processo(self.processo1) # Adiciona o processo de origem
        self.rede.adicionar_processo(self.processo2)
        self.rede.adicionar_fluxo(fluxo_invalido) # Adiciona o fluxo inválido
        self.processo1.adicionar_saida(fluxo_invalido) # Garante que o fluxo está na saída da origem
        self.assertFalse(self.rede.validar_conectividade())

    # Testa a validação de conectividade quando a rede contém processos sem fluxos associados.
    def test_validar_conectividade_processo_isolado(self):
        """Testa a validação de conectividade com um processo isolado."""
        self.rede.adicionar_processo(self.processo1) # Processo 1
        self.rede.adicionar_processo(self.processo2) # Processo 2
        # Sem adicionar nenhum fluxo
        self.assertTrue(self.rede.validar_conectividade()) # Consideramos válido ter processos isolados, apenas verificamos se fluxos conectados a processos existentes

    # Testa a validação de conectividade quando a rede está vazia.
    def test_validar_conectividade_rede_vazia(self):
        """Testa a validação de conectividade em uma rede vazia."""
        self.assertTrue(self.rede.validar_conectividade()) # Uma rede vazia é considerada conectivamente válida

if __name__ == '__main__':
    unittest.main()