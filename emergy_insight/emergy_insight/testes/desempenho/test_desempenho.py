import unittest
import time
import random # Para gerar dados de teste
from typing import List

# Importa as classes do modelo e do motor de cálculo
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.motor_calculo import MotorCalculoEmergetico
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# --- Funções Auxiliares para Geração de Dados de Teste ---
# Testes de desempenho precisam de dados em volume variável.
# Estas funções criam redes de processos e fluxos simuladas.

def criar_rede_simulada(num_processos: int, fluxos_por_processo: int) -> RedeProcessos:
    """
    Cria uma RedeProcessos simulada para testes de desempenho.
    Gera uma rede com num_processos interconectados de forma básica.

    Args:
        num_processos (int): O número total de processos a serem criados.
        fluxos_por_processo (int): O número médio de fluxos de entrada/saída por processo.

    Returns:
        RedeProcessos: Uma instância de RedeProcessos populada.
    """
    rede = RedeProcessos()
    processos: List[Processo] = []

    # Cria os processos
    for i in range(num_processos):
        p = Processo(id=f"P{i}", nome=f"Processo {i}")
        rede.adicionar_processo(p)
        processos.append(p)

    # Cria fluxos conectando processos (simulando uma rede) e alguns fluxos externos
    if num_processos > 0:
        fluxo_id_counter = 0
        for p_origem in processos:
            # Adiciona fluxos de saída deste processo
            for _ in range(random.randint(1, fluxos_por_processo)):
                fluxo_id_counter += 1
                # Aleatoriamente conecta a outro processo ou ao sistema exterior
                if random.random() > 0.8 and num_processos > 1: # 20% chance de ser interno
                     p_destino = random.choice([p for p in processos if p != p_origem]) # Evita self-loop simples
                     destino = p_destino
                     destino_nome = p_destino.nome
                else: # 80% chance de ir para o exterior ou ser um fluxo de entrada do sistema exterior
                     destino = None
                     destino_nome = "SistemaExterior" # Nome conceitual para o exterior

                # Cria o fluxo de SAÍDA do p_origem
                fluxo = Fluxo(
                    id=f"F{fluxo_id_counter}",
                    nome=f"Fluxo_{p_origem.id}_to_{destino.id if destino else 'Ext'}",
                    origem=p_origem,
                    destino=destino,
                    quantidade=random.uniform(1.0, 1000.0), # Quantidade aleatória
                    unidade="unidade",
                    tipo=random.choice(["Material", "Energia", "Serviço", "Produto", "Resíduo"])
                )
                rede.adicionar_fluxo(fluxo)
                p_origem.adicionar_saida(fluxo)
                if destino:
                    destino.adicionar_entrada(fluxo) # Adiciona no destino se for interno

        # Adiciona alguns fluxos de ENTRADA do sistema exterior para garantir que existam
        for _ in range(random.randint(num_processos // 4, num_processos // 2)): # Número de entradas externas proporcional ao número de processos
             fluxo_id_counter += 1
             p_destino = random.choice(processos)
             fluxo = Fluxo(
                 id=f"F{fluxo_id_counter}",
                 nome=f"Fluxo_Ext_to_{p_destino.id}",
                 origem=None,
                 destino=p_destino,
                 quantidade=random.uniform(1.0, 1000.0),
                 unidade="unidade",
                 tipo=random.choice(["Recurso Renovável", "Recurso Não Renovável", "Serviço Ambiental"])
             )
             rede.adicionar_fluxo(fluxo)
             p_destino.adicionar_entrada(fluxo)


    # Adiciona UEVs básicos para todos os tipos de fluxo gerados (necessário para o cálculo de emergia)
    parametros_uevs = ParametrosCalculo()
    tipos_unicos = set(f.tipo for f in rede.lista_fluxos)
    for tipo in tipos_unicos:
         # UEVs de exemplo (arbitrários)
         parametros_uevs.adicionar_uev(tipo, random.uniform(1.0e3, 1.0e6)) # UEVs aleatórios para simulação

    # Associa UEVs aos fluxos de entrada primários (origem é None)
    for fluxo in rede.lista_fluxos:
        if fluxo.origem is None:
             # Associa o UEV baseado no tipo do fluxo
            uev = parametros_uevs.get_uev(fluxo.tipo)
            if uev is not None:
                 fluxo.uev_associado = uev
            else:
                 # Define um UEV padrão se não encontrado, ou avisa/ignora
                 fluxo.uev_associado = 1.0 # UEV mínimo > 0 para cálculo básico

    return rede # A rede retornada tem fluxos e processos, alguns fluxos de entrada já têm UEVs associados

# --- Classe de Testes de Desempenho ---

class TestDesempenhoMotorCalculo(unittest.TestCase):
    """
    Testes de desempenho para o MotorCalculoEmergetico.
    Mede o tempo de execução do cálculo com diferentes tamanhos de rede.
    """

    # Configuração para os testes, pode ser usado para inicializar o motor, se necessário.
    def setUp(self):
        """Configura o motor de cálculo antes de cada teste."""
        self.motor = MotorCalculoEmergetico()
        # Parâmetros básicos de cálculo (UEVs e índices) - necessários para executar o motor
        self.parametros_basicos = ParametrosCalculo()
        self.parametros_basicos.adicionar_uev("Material", 1.0e4)
        self.parametros_basicos.adicionar_uev("Energia", 1.0e5)
        self.parametros_basicos.adicionar_uev("Serviço", 5.0e4)
        self.parametros_basicos.adicionar_uev("Recurso Renovável", 2.0e3)
        self.parametros_basicos.adicionar_uev("Recurso Não Renovável", 3.0e5)
        self.parametros_basicos.adicionar_uev("Serviço Ambiental", 1.0e6)
        self.parametros_basicos.indices_selecionados = ["NEYR", "ELR", "ESI"]


    # Teste de desempenho para uma rede pequena.
    def test_desempenho_rede_pequena(self):
        """Mede o tempo de cálculo para uma rede pequena (ex: 10 processos, 30 fluxos)."""
        print("\n--- Teste de Desempenho: Rede Pequena ---")
        num_processos = 10
        fluxos_por_processo = 3 # Cerca de 3 fluxos por processo
        rede = criar_rede_simulada(num_processos, fluxos_por_processo)
        print(f"Rede criada: {len(rede.lista_processos)} processos, {len(rede.lista_fluxos)} fluxos.")

        start_time = time.time() # Registra o tempo de início
        # Executa o cálculo emergético
        # O método executar no MotorCalculoEmergetico precisará associar os UEVs corretos aos fluxos
        # que não têm origem externa, baseado nos parâmetros e na rede.
        # Para este teste, a função criar_rede_simulada já associa UEVs aos fluxos de entrada primários (origem=None).
        # Em uma implementação real, o motor faria essa associação para TODOS os fluxos de entrada.
        resultado = self.motor.executar(rede, self.parametros_basicos)
        end_time = time.time() # Registra o tempo de fim

        execution_time = end_time - start_time
        print(f"Tempo de execução para rede pequena: {execution_time:.4f} segundos")

        # Exemplo de um assert de desempenho (ajustar o valor limite conforme necessário)
        # self.assertLess(execution_time, 1.0, "O cálculo da rede pequena demorou muito.")


    # Teste de desempenho para uma rede média.
    def test_desempenho_rede_media(self):
        """Mede o tempo de cálculo para uma rede média (ex: 100 processos, 300 fluxos)."""
        print("\n--- Teste de Desempenho: Rede Média ---")
        num_processos = 100
        fluxos_por_processo = 3
        rede = criar_rede_simulada(num_processos, fluxos_por_processo)
        print(f"Rede criada: {len(rede.lista_processos)} processos, {len(rede.lista_fluxos)} fluxos.")

        start_time = time.time()
        resultado = self.motor.executar(rede, self.parametros_basicos)
        end_time = time.time()

        execution_time = end_time - start_time
        print(f"Tempo de execução para rede média: {execution_time:.4f} segundos")

        # Exemplo de assert
        # self.assertLess(execution_time, 5.0, "O cálculo da rede média demorou muito.")

    # Teste de desempenho para uma rede grande.
    def test_desempenho_rede_grande(self):
        """Mede o tempo de cálculo para uma rede grande (ex: 500 processos, 1500 fluxos)."""
        print("\n--- Teste de Desempenho: Rede Grande ---")
        num_processos = 500
        fluxos_por_processo = 3
        rede = criar_rede_simulada(num_processos, fluxos_por_processo)
        print(f"Rede criada: {len(rede.lista_processos)} processos, {len(rede.lista_fluxos)} fluxos.")

        start_time = time.time()
        resultado = self.motor.executar(rede, self.parametros_basicos)
        end_time = time.time()

        execution_time = end_time - start_time
        print(f"Tempo de execução para rede grande: {execution_time:.4f} segundos")

        # Exemplo de assert
        # self.assertLess(execution_time, 30.0, "O cálculo da rede grande demorou muito.")


    # --- Exemplo Conceitual de Teste de Desempenho de Importação LCI ---
    # Testar o desempenho da importação LCI exigiria a criação de arquivos CSV de tamanho variável
    # e a medição do tempo de execução do método importar_para_rede.

    # def test_desempenho_importacao_lci(self):
    #     """Mede o tempo de importação de dados LCI a partir de um arquivo grande."""
    #     print("\n--- Teste de Desempenho: Importação LCI ---")
    #     # Crie um arquivo CSV grande simulado para este teste
    #     caminho_arquivo_grande = "/caminho/temporario/lci_grande.csv"
    #     num_linhas = 10000 # Exemplo: 10.000 linhas no arquivo CSV
    #     # Implemente uma função auxiliar para gerar_csv_lci_grande(caminho_arquivo_grande, num_linhas)
    #
    #     base_lci_grande = BaseDadosLCI(tipo="CSV", conexao_info=caminho_arquivo_grande)
    #     rede_para_importar = RedeProcessos()
    #
    #     start_time = time.time()
    #     sucesso_importacao = base_lci_grande.importar_para_rede(rede_para_importar)
    #     end_time = time.time()
    #
    #     execution_time = end_time - start_time
    #     print(f"Tempo de importação de {num_linhas} linhas: {execution_time:.4f} segundos")
    #
    #     # Limpe o arquivo temporário
    #     # os.remove(caminho_arquivo_grande)
    #
    #     # self.assertTrue(sucesso_importacao)
    #     # self.assertGreater(len(rede_para_importar.lista_fluxos), 0) # Verificar se algo foi importado
    #     # self.assertLess(execution_time, 10.0, "A importação LCI demorou muito.")


if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)