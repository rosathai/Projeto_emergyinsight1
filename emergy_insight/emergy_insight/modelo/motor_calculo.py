import pandas as pd # Usaremos pandas DataFrames para as tabelas de resultados
from typing import List, Dict, Any, Optional
# Importa as classes do modelo que o motor irá utilizar e gerar
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.resultado import ResultadoAnalise
from emergy_insight.modelo.processo import Processo
from emergy_insight.modelo.fluxo import Fluxo

# Classe responsável por executar os cálculos emergéticos na rede de processos.
# Utiliza os parâmetros definidos para calcular a emergia dos fluxos,
# as transformidades e os índices emergéticos.
class MotorCalculoEmergetico:
    """
    Executa os cálculos emergéticos em uma dada RedeProcessos, utilizando
    os ParametrosCalculo fornecidos. Produz um objeto ResultadoAnalise.
    """
    def __init__(self):
        """
        Inicializa o Motor de Cálculo Emergético.
        """
        # O motor de cálculo em si não precisa de atributos de estado complexos na inicialização,
        # pois ele opera sobre os dados fornecidos nos métodos.
        pass

    # Método principal que orquestra todo o processo de cálculo.
    # Recebe a rede e os parâmetros, realiza os cálculos e retorna o objeto ResultadoAnalise.
    def executar(self, rede: RedeProcessos, params: ParametrosCalculo) -> ResultadoAnalise:
        """
        Executa o cálculo emergético completo na rede de processos.

        Args:
            rede (RedeProcessos): A rede de processos e fluxos a ser analisada.
            params (ParametrosCalculo): Os parâmetros de cálculo (UEVs, índices selecionados).

        Returns:
            ResultadoAnalise: Um objeto contendo todos os resultados da análise.

        Raises:
            ValueError: Se a rede ou os parâmetros não forem válidos para cálculo.
            Exception: Para outros erros durante o cálculo.
        """
        print("Iniciando execução do cálculo emergético...")

        # --- Etapa 1: Validações Iniciais ---
        if not rede or not rede.lista_processos or not rede.lista_fluxos:
            raise ValueError("A RedeProcessos está vazia ou inválida para cálculo.")
        if not params or not params.base_uevs:
            raise ValueError("Os ParametrosCalculo estão vazios ou sem UEVs definidos.")

        # Opcional: Validar conectividade da rede antes de calcular
        # if not rede.validar_conectividade():
        #     print("Aviso: A rede pode ter problemas de conectividade, mas o cálculo continuará.")


        # --- Etapa 2: Calcular Emergia dos Fluxos de Entrada Primários ---
        # Identifica os fluxos que entram no sistema (origem é None).
        fluxos_entrada_primaria = [f for f in rede.lista_fluxos if f.origem is None]

        # Associa UEVs e calcula a emergia para cada fluxo de entrada primário.
        # Se um UEV não for encontrado para um tipo de fluxo de entrada primário,
        # sua emergia será considerada 0 ou o cálculo falhará, dependendo da regra.
        # Aqui, vamos assumir que se o UEV não for encontrado, a emergia é 0,
        # mas um aviso deve ser emitido (ou a validação pré-cálculo na GUI deve pegar isso).
        total_emergia_sistema = 0.0
        for fluxo in fluxos_entrada_primaria:
            # Tenta obter o UEV para o tipo de fluxo
            uev = params.get_uev(fluxo.tipo)

            if uev is not None:
                # Associa o UEV encontrado ao fluxo (para referência futura)
                fluxo.uev_associado = uev
                # Calcula a emergia do fluxo
                emergia_fluxo = self.calcular_emergia_fluxo(fluxo)
                # Associa a emergia calculada ao fluxo
                fluxo.set_emergia(emergia_fluxo)
                # Soma à emergia total do sistema
                total_emergia_sistema += emergia_fluxo
                print(f"Emergia calculada para Fluxo '{fluxo.nome}' ({fluxo.id}): {emergia_fluxo:.4e} sej")
            else:
                # Se o UEV não for encontrado, a emergia é 0 para este fluxo de entrada primário.
                fluxo.uev_associado = None # Indica que nenhum UEV foi usado
                fluxo.set_emergia(0.0)
                print(f"Aviso: UEV não encontrado para o tipo '{fluxo.tipo}' do Fluxo '{fluxo.nome}' ({fluxo.id}). Emergia considerada 0.")

        print(f"\nEmergia Total do Sistema (soma das entradas primárias): {total_emergia_sistema:.4e} sej")

        # --- Etapa 3: Calcular Transformidades dos Fluxos de Saída Úteis ---
        # Identifica os fluxos de saída do sistema (destino é None) que são considerados "úteis".
        # A definição de "útil" pode variar. Para simplificar, consideramos todos os fluxos
        # de saída para o Sistema Exterior (destino is None) como potencialmente úteis
        # e calculamos sua transformidade em relação à emergia total do sistema.
        # Se houver múltiplos produtos úteis, a emergia total é alocada entre eles.
        # Uma abordagem comum é alocar a emergia total proporcionalmente à quantidade,
        # energia ou outra métrica dos co-produtos.
        # Para este exemplo, assumimos que há um ou mais produtos principais e calculamos a transformidade
        # para cada fluxo de saída para o exterior. Se houver múltiplos, a interpretação da transformidade individual
        # requer cuidado (não são transformidades independentes se a emergia total é compartilhada).
        # Uma abordagem mais robusta calcularia a transformidade do "produto conjunto" ou alocaria a emergia.

        # Vamos calcular a transformidade para CADA fluxo de saída para o exterior,
        # usando a EMERGIA TOTAL do sistema como base. Isso implica que a emergia total
        # "suporta" a produção de todos os outputs.
        fluxos_saida_sistema = [f for f in rede.lista_fluxos if f.destino is None]

        for fluxo_saida in fluxos_saida_sistema:
             # A transformidade é Emergia Total / Quantidade do Output
             # Evita divisão por zero se a quantidade for 0.
             if fluxo_saida.quantidade > 0:
                 transformidade_fluxo = self.calcular_transformidade_fluxo(total_emergia_sistema, fluxo_saida.quantidade)
                 fluxo_saida.set_transformidade(transformidade_fluxo)
                 print(f"Transformidade calculada para Fluxo de Saída '{fluxo_saida.nome}' ({fluxo_saida.id}): {transformidade_fluxo:.4e} sej/{fluxo_saida.unidade}")
             else:
                 fluxo_saida.set_transformidade(None) # Transformidade indefinida se quantidade for 0
                 print(f"Aviso: Quantidade zero para o Fluxo de Saída '{fluxo_saida.nome}' ({fluxo_saida.id}). Transformidade não calculada.")


        # --- Etapa 4: Calcular Índices Emergéticos Selecionados ---
        # Esta etapa requer categorizar as entradas primárias (R, N, F) e somar suas emergias.
        # Assumimos que os tipos de fluxo de entrada primários (origem is None)
        # correspondem a categorias R, N ou F ou uma combinação delas.
        # Precisamos de uma regra ou mapeamento para categorizar os tipos de fluxo.
        # Para este exemplo, vamos usar uma regra simples baseada no nome/tipo:
        # 'Recurso Renovável' -> R
        # 'Recurso Não Renovável' -> N
        # 'Serviço', 'Dinheiro', 'Eletricidade Comprada', etc. -> F (Feedback/Comprado)
        # Outros tipos de entrada primária podem ser ignorados ou tratados como N por padrão.

        emergia_r = 0.0 # Emergia de entradas renováveis
        emergia_n = 0.0 # Emergia de entradas não renováveis
        emergia_f = 0.0 # Emergia de entradas de feedback/compradas

        for fluxo in fluxos_entrada_primaria:
            if fluxo.emergia_calculada is not None: # Considera apenas fluxos com emergia calculada (UEV encontrado)
                tipo_normalizado = fluxo.tipo.lower().strip() # Normaliza o tipo para comparação

                if 'renovavel' in tipo_normalizado:
                    emergia_r += fluxo.emergia_calculada
                elif 'nao renovavel' in tipo_normalizado or 'não renovavel' in tipo_normalizado:
                     emergia_n += fluxo.emergia_calculada
                elif 'servico' in tipo_normalizado or 'dinheiro' in tipo_normalizado or 'comprada' in tipo_normalizado or 'eletricidade' in tipo_normalizado:
                    emergia_f += fluxo.emergia_calculada
                else:
                    # Se o tipo não se encaixa nas categorias R ou F, considera como Não Renovável (N) por padrão.
                    # Isso pode precisar de ajuste dependendo da metodologia emergética específica.
                    print(f"Aviso: Tipo de fluxo de entrada primário '{fluxo.tipo}' não categorizado (R/N/F). Considerado Não Renovável (N).")
                    emergia_n += fluxo.emergia_calculada


        print(f"\nEmergia por Categoria de Entrada Primária:")
        print(f"  Renovável (R): {emergia_r:.4e} sej")
        print(f"  Não Renovável (N): {emergia_n:.4e} sej")
        print(f"  Feedback (F): {emergia_f:.4e} sej")
        # Verifica se a soma das categorias é igual à emergia total do sistema (deve ser)
        # self.assertAlmostEqual(total_emergia_sistema, emergia_r + emergia_n + emergia_f, places=9)


        # Calcula os índices selecionados
        indices_calculados: Dict[str, float] = {}

        for indice_nome in params.indices_selecionados:
            indice_nome_upper = indice_nome.upper() # Normaliza para maiúsculas

            if indice_nome_upper == "NEYR": # Net Emergy Yield Ratio
                # NEYR = (R + N + F) / F
                # Representa o retorno emergético líquido em relação ao feedback investido.
                if emergia_f > 0:
                    neyr = (emergia_r + emergia_n + emergia_f) / emergia_f
                    indices_calculados["NEYR"] = neyr
                    print(f"Índice NEYR calculado: {neyr:.4f}")
                else:
                    indices_calculados["NEYR"] = float('inf') # Ou outro indicador de indefinido
                    print("Índice NEYR indefinido: Emergia de Feedback é zero.")

            elif indice_nome_upper == "ELR": # Environmental Loading Ratio
                # ELR = (N + F) / R
                # Indica a carga ambiental do sistema em relação aos recursos renováveis utilizados.
                if emergia_r > 0:
                    elr = (emergia_n + emergia_f) / emergia_r
                    indices_calculados["ELR"] = elr
                    print(f"Índice ELR calculado: {elr:.4f}")
                else:
                    indices_calculados["ELR"] = float('inf') # Ou outro indicador
                    print("Índice ELR indefinido: Emergia Renovável é zero.")

            elif indice_nome_upper == "ESI": # Environmental Sustainability Index
                # ESI = NEYR / ELR
                # Combina NEYR e ELR para dar uma indicação geral de sustentabilidade.
                # Um ESI > 1 sugere sustentabilidade a longo prazo dependendo do contexto.
                neyr_val = indices_calculados.get("NEYR") # Pega o NEYR já calculado
                elr_val = indices_calculados.get("ELR") # Pega o ELR já calculado

                if neyr_val is not None and elr_val is not None and elr_val > 0 and elr_val != float('inf'):
                     # Evita divisão por zero ou inf
                     if neyr_val == float('inf'): # Se NEYR é inf e ELR é finito e > 0, ESI é inf
                         esi = float('inf')
                     else:
                         esi = neyr_val / elr_val

                     indices_calculados["ESI"] = esi
                     print(f"Índice ESI calculado: {esi:.4f}")
                else:
                    indices_calculados["ESI"] = None # Ou outro indicador
                    print("Índice ESI indefinido: NEYR ou ELR não calculados ou inválidos.")

            # Adicionar lógica para calcular outros índices aqui, se necessário.
            # elif indice_nome_upper == "OUTRO_INDICE":
            #     # Calcular e adicionar ao dicionário indices_calculados
            #     pass

            else:
                print(f"Aviso: Índice '{indice_nome}' selecionado, mas não implementado para cálculo.")


        # --- Etapa 5: Preparar Tabelas de Resultados ---
        # Cria pandas DataFrames para as tabelas de fluxos e índices.

        # Tabela de Fluxos e Emergia: Inclui todos os fluxos da rede com seus resultados calculados.
        fluxos_data_for_table = []
        for fluxo in rede.lista_fluxos:
            fluxos_data_for_table.append({
                "ID Fluxo": fluxo.id,
                "Nome": fluxo.nome,
                "Origem ID": fluxo.origem.id if fluxo.origem else "SistemaExterior",
                "Destino ID": fluxo.destino.id if fluxo.destino else "SistemaExterior",
                "Quantidade": fluxo.quantidade,
                "Unidade": fluxo.unidade,
                "Tipo": fluxo.tipo,
                "UEV Associado": fluxo.uev_associado, # UEV usado para entrada primária
                "Emergia Calculada (sej)": fluxo.emergia_calculada, # Só estará preenchido para entradas primárias com UEV
                "Transformidade Calculada (sej/unidade)": fluxo.transformidade_calculada # Só estará preenchido para saídas úteis
            })
        tabela_fluxos_emergia_df = pd.DataFrame(fluxos_data_for_table)

        # Tabela de Índices: Inclui os índices calculados.
        indices_data_for_table = [{"Índice": nome, "Valor": valor} for nome, valor in indices_calculados.items()]
        tabela_indices_df = pd.DataFrame(indices_data_for_table)


        # --- Etapa 6: Gerar Diagrama (Conceitual) ---
        # A geração real de um diagrama emergético é complexa e requer bibliotecas gráficas.
        # Para esta implementação, apenas armazenamos uma string indicativa ou um placeholder.
        diagrama_emergia_representacao = "Diagrama Emergético (a ser gerado graficamente)"
        # Em uma implementação real:
        # - Usar NetworkX para modelar o grafo da rede.
        # - Usar Matplotlib, Graphviz ou outra biblioteca para renderizar o grafo.
        # - Adicionar informações emergéticas (valores, símbolos de Odum) à visualização.
        # - O resultado poderia ser um objeto gráfico, um caminho para um arquivo de imagem, etc.


        # --- Etapa 7: Criar e Retornar ResultadoAnalise ---
        # Agrega todos os resultados em um objeto ResultadoAnalise.
        resultado_analise = ResultadoAnalise(
            emergia_total_sistema=total_emergia_sistema,
            tabela_fluxos_emergia=tabela_fluxos_emergia_df, # Passa o DataFrame
            tabela_indices=tabela_indices_df, # Passa o DataFrame
            diagrama_emergia=diagrama_emergia_representacao # Passa a representação
        )

        print("Cálculo emergético concluído com sucesso.")
        return resultado_analise


    # Método auxiliar para calcular a emergia de um fluxo.
    # Assume que o fluxo é uma entrada primária (origem is None) e tem um UEV associado.
    def calcular_emergia_fluxo(self, fluxo: Fluxo) -> float:
        """
        Calcula a emergia de um fluxo de entrada primário.

        Args:
            fluxo (Fluxo): O fluxo de entrada primário (origem is None) com UEV associado.

        Returns:
            float: O valor da emergia calculada em sej.

        Raises:
            ValueError: Se o fluxo não for uma entrada primária ou não tiver UEV associado.
        """
        # Verifica se é um fluxo de entrada primário e se tem UEV associado
        # A validação principal é feita no método 'executar', mas esta é uma salvaguarda.
        if fluxo.origem is not None:
            # Este método é destinado a fluxos de entrada primários.
            # Fluxos internos ou de saída não têm emergia calculada diretamente por UEV.
            # Retornamos 0 ou levantamos um erro dependendo da regra desejada.
            # Vamos retornar 0 e imprimir um aviso, pois o 'executar' já filtra.
            # print(f"Aviso: calcular_emergia_fluxo chamado para fluxo não primário '{fluxo.id}'. Retornando 0.")
            return 0.0

        if fluxo.uev_associado is None:
             # Isso não deveria acontecer se a validação em 'executar' for eficaz,
             # mas é uma salvaguarda.
             print(f"Aviso: Fluxo de entrada primário '{fluxo.id}' sem UEV associado. Retornando 0.")
             return 0.0


        # Emergia = Quantidade do fluxo * UEV associado
        # Garante que a quantidade seja positiva para o cálculo de emergia.
        quantidade_positiva = abs(fluxo.quantidade)
        emergia = quantidade_positiva * fluxo.uev_associado

        return emergia

    # Método auxiliar para calcular a transformidade de um fluxo de saída útil.
    # Assume que o fluxo é uma saída do sistema (destino is None).
    def calcular_transformidade_fluxo(self, emergia_total_sistema: float, quantidade_output: float) -> float:
        """
        Calcula a transformidade de um fluxo de saída útil.

        Args:
            emergia_total_sistema (float): A emergia total que entra na fronteira do sistema (em sej).
            quantidade_output (float): A quantidade do fluxo de saída útil (em sua unidade natural).

        Returns:
            float: O valor da transformidade calculada em sej/unidade do output.

        Raises:
            ValueError: Se a quantidade de output for zero.
        """
        # Verifica se a quantidade de output é maior que zero para evitar divisão por zero.
        if quantidade_output <= 0:
            # Levantamos um erro porque a transformidade não é definida para quantidade zero.
            raise ValueError("Não é possível calcular a transformidade para uma quantidade de output zero ou negativa.")

        # Transformidade = Emergia Total do Sistema / Quantidade do Output
        transformidade = emergia_total_sistema / quantidade_output

        return transformidade

    # Método auxiliar conceitual para calcular um índice emergético específico.
    # Em uma implementação real, teria lógica para NEYR, ELR, ESI, etc.
    # O método 'executar' já implementa o cálculo dos índices, então este método
    # auxiliar pode não ser estritamente necessário como um método público separado,
    # mas a lógica interna de 'executar' para cada índice poderia ser extraída
    # para métodos privados (_calcular_neyr, _calcular_elr, etc.) se a lógica for complexa.
    # Para este exemplo, a lógica já está embutida em 'executar'.
    # def calcular_indice(self, nome_indice: str, emergia_r: float, emergia_n: float, emergia_f: float) -> Optional[float]:
    #     """
    #     Calcula um índice emergético específico.
    #     (Lógica implementada diretamente em 'executar' por enquanto).
    #     """
    #     pass # Lógica no método executar

# Adicionando métodos to_dict e from_dict ao DataFrame do pandas para compatibilidade com serialização do ProjetoAnalise
# Nota: Isso não é o ideal em produção, pois modifica uma classe externa.
# Uma abordagem melhor seria ter funções auxiliares de serialização/desserialização
# no módulo projeto.py que saibam como lidar com DataFrames.
# Para fins de demonstração e compatibilidade com os testes de ProjetoAnalise,
# adicionamos métodos simples aqui.

# Em resultado.py, a serialização/desserialização de DataFrames já está tratada
# de forma mais genérica, esperando que o objeto de tabela tenha um método to_dict/from_dict
# ou seja serializável diretamente. O MockDataTable usado nos testes tem um método to_dict.
# Quando usarmos pandas DataFrames reais, eles já possuem to_dict() e from_dict().

# Portanto, não precisamos adicionar métodos to_dict/from_dict aqui em motor_calculo.py
# para os DataFrames, pois a classe ResultadoAnalise e ProjetoAnalise já esperam isso
# dos objetos de tabela que recebem/salvam.

