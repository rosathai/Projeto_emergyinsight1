import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
import os
from typing import Optional, Any, List, Dict

# Importa as classes do modelo e dados
from emergy_insight.modelo.projeto import ProjetoAnalise
from emergy_insight.modelo.rede_processos import RedeProcessos
from emergy_insight.modelo.parametros import ParametrosCalculo
from emergy_insight.modelo.motor_calculo import MotorCalculoEmergetico
from emergy_insight.dados.base_dados_lci import BaseDadosLCI


# Importar classes específicas para type hints se necessário (embora Any possa ser usado para simplificar)
# from emergy_insight.modelo.processo import Processo
# from emergy_insight.modelo.fluxo import Fluxo
# from emergy_insight.modelo.resultado import ResultadoAnalise

# Classe que implementa a Interface Gráfica do Usuário para o Analista Emergético.
# Atua como a View e o Controller, gerenciando a interação do usuário e orquestrando
# as operações nas classes do modelo (Model).

print("Script interface_usuario.py iniciado.")

class InterfaceUsuario:
    """
    Interface Gráfica do Usuário para o sistema EmergyInsight.
    Permite ao Analista Emergético interagir com as funcionalidades do sistema.
    """

    def __init__(self):
        """
        Inicializa a interface do usuário e a janela principal da aplicação.
        Cria a janela principal, configura menus e layouts básicos.
        """
        # Atributo: root (tk.Tk) - A janela principal da aplicação Tkinter.
        self.root = tk.Tk()
        self.root.title("EmergyInsight - Análise Emergética de Software")
        self.root.geometry("800x600")  # Define um tamanho inicial para a janela

        # Atributo: projeto_atual (Optional[ProjetoAnalise]) - Referência ao projeto de análise carregado ou em edição. Inicialmente None.
        self.projeto_atual: Optional[ProjetoAnalise] = None

        # Atributo: motor_calculo (MotorCalculoEmergetico) - Instância do motor de cálculo, pode ser criada uma vez.
        self.motor_calculo = MotorCalculoEmergetico()

        # --- Configuração da Interface ---
        self._criar_menus()
        self._criar_layout_principal()
        self._atualizar_status("Pronto.")  # Status inicial
        print("InterfaceUsuario.__init__ concluído.")

        # UC01: Gerenciar Projeto - Salvar Projeto
    def _salvar_projeto(self) -> bool:
        """Salva o projeto atual. Se não tiver caminho, chama _salvar_projeto_como."""
        print("_salvar_projeto chamado.")  # Print para depuração
        if not self.projeto_atual or self.projeto_atual.status == "Fechado":
            messagebox.showinfo("Salvar Projeto", "Nenhum projeto aberto ou válido para salvar.")
            self._atualizar_status("Tentativa de salvar sem projeto válido.")
            return False  # Indica que não salvou

        # Se o projeto já tem um caminho, tenta salvar diretamente
        if self.projeto_atual.caminho_arquivo:
            self._atualizar_status(f"Salvando projeto em: {self.projeto_atual.caminho_arquivo}...")
            try:
                self.projeto_atual.salvar()
                self._atualizar_interface_projeto()  # Atualiza status na interface (para 'Salvo')
                self._atualizar_status(f"Projeto salvo em: {self.projeto_atual.caminho_arquivo}")
                # messagebox.showinfo("Salvar Projeto", "Projeto salvo com sucesso.") # Pode ser excessivo em cada salvamento
                return True  # Indica sucesso

            except Exception as e:
                messagebox.showerror("Erro ao Salvar",
                                     f"Erro ao salvar projeto: {e}\nDetalhes: {e}")  # Mostra mais detalhes do erro
                self._atualizar_status(f"Erro ao salvar projeto: {e}")
                return False  # Indica falha
        else:
            # Se não tem caminho, chama "Salvar Como"
            print("Projeto sem caminho definido, chamando _salvar_projeto_como.")  # Print para depuração
            return self._salvar_projeto_como()

    # UC01: Gerenciar Projeto - Salvar Projeto Como
    def _salvar_projeto_como(self) -> bool:
        """Salva o projeto atual em um novo local especificado pelo usuário."""
        print("_salvar_projeto_como chamado.")  # Print para depuração
        if not self.projeto_atual or self.projeto_atual.status == "Fechado":
            messagebox.showinfo("Salvar Projeto Como", "Nenhum projeto aberto ou válido para salvar.")
            self._atualizar_status("Tentativa de salvar como sem projeto válido.")
            return False  # Indica que não salvou

        # Abre um diálogo para o usuário escolher o local e nome do arquivo
        caminho_arquivo = filedialog.asksaveasfilename(
            defaultextension=".ei",
            filetypes=[("Arquivos Emergy Insight", "*.ei"), ("Todos os arquivos", "*.*")],
            title="Salvar Projeto EmergyInsight Como",
            # Sugere nome baseado no nome do projeto, substituindo espaços por underscore
            initialfile=f"{self.projeto_atual.nome.replace(' ', '_')}.ei" if self.projeto_atual and self.projeto_atual.nome else "novo_projeto.ei"
        )

        if not caminho_arquivo:  # Usuário cancelou
            self._atualizar_status("Operação de salvar projeto como cancelada.")
            return False  # Indica que não salvou

        # Define o caminho no projeto e tenta salvar
        self.projeto_atual.caminho_arquivo = caminho_arquivo
        print(f"Caminho definido em projeto_atual: {self.projeto_atual.caminho_arquivo}")  # Print para depuração
        return self._salvar_projeto()  # Chama o método salvar, que agora tem um caminho e tentará salvar

    # Método interno para criar a barra de menus da aplicação.
    def _criar_menus(self):
        """Cria a barra de menus com as opções de Projeto, Dados, Análise e Resultados."""
        # Atributo: menubar (tk.Menu) - A barra de menus principal.
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Menu Projeto (UC01)
        # Atributo: menu_projeto (tk.Menu) - Menu para operações relacionadas ao projeto (Criar, Abrir, Salvar, Fechar).
        menu_projeto = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Projeto", menu=menu_projeto)
        menu_projeto.add_command(label="Novo Projeto...", command=self._novo_projeto)
        menu_projeto.add_command(label="Abrir Projeto...", command=self._abrir_projeto)
        menu_projeto.add_command(label="Salvar Projeto", command=self._salvar_projeto)
        menu_projeto.add_command(label="Salvar Projeto Como...", command=self._salvar_projeto_como)
        menu_projeto.add_separator()
        menu_projeto.add_command(label="Fechar Projeto", command=self._fechar_projeto)
        menu_projeto.add_separator()
        menu_projeto.add_command(label="Sair", command=self.root.quit)

        # Menu Dados (UC02, UC03)
        # Atributo: menu_dados (tk.Menu) - Menu para importação de dados LCI e gerenciamento da rede.
        menu_dados = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Dados", menu=menu_dados)
        menu_dados.add_command(label="Importar Dados LCI...", command=self._importar_dados_lci)
        menu_dados.add_command(label="Visualizar Rede de Processos", command=self._visualizar_rede)
        # Adicionar/Editar processos/fluxos manualmente (funcionalidades mais avançadas não detalhadas aqui)
        # menu_dados.add_command(label="Gerenciar Rede Manualmente...", command=self._gerenciar_rede_manual)

        # Menu Análise (UC04, UC05)
        # Atributo: menu_analise (tk.Menu) - Menu para definir parâmetros e executar o cálculo.
        menu_analise = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Análise", menu=menu_analise)
        menu_analise.add_command(label="Definir Parâmetros de Cálculo...", command=self._definir_parametros_calculo)
        menu_analise.add_separator()
        menu_analise.add_command(label="Executar Cálculo Emergético", command=self._executar_calculo)

        # Menu Resultados (UC06, UC07)
        # Atributo: menu_resultados (tk.Menu) - Menu para visualizar resultados e gerar relatórios.
        menu_resultados = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Resultados", menu=menu_resultados)
        menu_resultados.add_command(label="Visualizar Resultados", command=self._visualizar_resultados)
        menu_resultados.add_command(label="Gerar Relatório...", command=self._gerar_relatorio)

    # Método interno para criar o layout principal da janela.
    # Inclui áreas para informações do projeto, resumo da rede, resultados e uma barra de status.
    def _criar_layout_principal(self):
        """Cria os widgets e organiza o layout principal da janela."""
        # Frame principal que conterá outras seções
        # Atributo: main_frame (ttk.Frame) - Frame que agrupa os principais conteúdos da janela.
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)  # Preenche e expande com a janela

        # Área para informações gerais do projeto
        # Atributo: info_frame (ttk.LabelFrame) - LabelFrame para agrupar informações do projeto.
        info_frame = ttk.LabelFrame(self.main_frame, text="Informações do Projeto", padding="10")
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)

        # Labels para exibir nome, descrição e status do projeto
        self.lbl_nome_projeto = ttk.Label(info_frame, text="Nome: ")
        self.lbl_nome_projeto.grid(row=0, column=0, sticky=tk.W, padx=2, pady=2)
        self.lbl_descricao_projeto = ttk.Label(info_frame, text="Descrição: ")
        self.lbl_descricao_projeto.grid(row=1, column=0, sticky=tk.W, padx=2, pady=2)
        self.lbl_status_projeto = ttk.Label(info_frame, text="Status: ")
        self.lbl_status_projeto.grid(row=2, column=0, sticky=tk.W, padx=2, pady=2)

        # Área para resumo da rede (número de processos/fluxos)
        # Atributo: network_summary_frame (ttk.LabelFrame) - LabelFrame para resumo da rede.
        network_summary_frame = ttk.LabelFrame(self.main_frame, text="Resumo da Rede", padding="10")
        network_summary_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)

        # Labels para exibir contagem de processos e fluxos
        self.lbl_num_processos = ttk.Label(network_summary_frame, text="Processos: 0")
        self.lbl_num_processos.grid(row=0, column=0, sticky=tk.W, padx=2, pady=2)
        self.lbl_num_fluxos = ttk.Label(network_summary_frame, text="Fluxos: 0")
        self.lbl_num_fluxos.grid(row=1, column=0, sticky=tk.W, padx=2, pady=2)

        # Área principal para exibir resultados ou detalhes da rede (usando um Text widget simples por enquanto)
        # Atributo: results_area (tk.Text) - Área de texto para exibir resultados ou detalhes.
        self.results_area = tk.Text(self.main_frame, wrap=tk.WORD, state=tk.DISABLED)  # Começa desabilitado
        self.results_area.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)

        # Configura a expansão de linhas e colunas
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(1, weight=1)  # Faz a área de resultados expandir verticalmente

        # Barra de status na parte inferior
        # Atributo: status_bar (ttk.Label) - Label na parte inferior para exibir mensagens de status.
        self.status_bar = ttk.Label(self.root, text="Pronto.", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # Método para atualizar o texto na barra de status.
    def _atualizar_status(self, mensagem: str):
        """Atualiza o texto exibido na barra de status."""
        self.status_bar.config(text=mensagem)
        self.root.update_idletasks()  # Força a atualização visual

    # Método para limpar a área principal de resultados e inserir novo texto.
    def _exibir_na_area_resultados(self, texto: str):
        """Limpa a área de resultados e insere o texto fornecido."""
        self.results_area.config(state=tk.NORMAL)  # Habilita para edição/inserção
        self.results_area.delete("1.0", tk.END)  # Limpa conteúdo atual
        self.results_area.insert(tk.END, texto)  # Insere novo texto
        self.results_area.config(state=tk.DISABLED)  # Desabilita novamente

    # --- Callbacks dos Menus/Botões (Implementação dos Casos de Uso) ---

    # UC01: Gerenciar Projeto - Novo Projeto
    def _novo_projeto(self):
        """Cria um novo projeto de análise emergética."""
        if self.projeto_atual and self.projeto_atual.status != "Fechado":
            # Pergunta ao usuário se deseja salvar o projeto atual antes de criar um novo
            resposta = messagebox.askyesnocancel("Salvar Projeto?",
                                                 "Projeto atual não salvo. Deseja salvar antes de criar um novo?")
            if resposta is True:  # Sim, quer salvar
                if not self._salvar_projeto():  # Tenta salvar, se falhar cancela a operação
                    return  # Não cria novo projeto se o salvamento falhar
            elif resposta is False:  # Não, não quer salvar
                pass  # Continua para criar o novo projeto
            else:  # Cancelar
                return  # Aborta a operação de criar novo projeto

        # Solicita nome e descrição ao usuário
        nome = simpledialog.askstring("Novo Projeto", "Digite o nome do projeto:")
        if nome is None:  # Usuário cancelou
            return

        descricao = simpledialog.askstring("Novo Projeto", "Digite a descrição do projeto:", initialvalue="")

        # Cria a instância do novo projeto
        self.projeto_atual = ProjetoAnalise.criar_novo(nome, descricao if descricao is not None else "")

        # Atualiza a interface para mostrar as informações do novo projeto
        self._atualizar_interface_projeto()
        self._atualizar_status(f"Novo projeto '{nome}' criado.")

    # UC01: Gerenciar Projeto - Abrir Projeto
    def _abrir_projeto(self):
        """Abre um projeto de análise emergética existente a partir de um arquivo."""
        if self.projeto_atual and self.projeto_atual.status != "Fechado":
            # Pergunta ao usuário se deseja salvar o projeto atual
            resposta = messagebox.askyesnocancel("Salvar Projeto?",
                                                 "Projeto atual não salvo. Deseja salvar antes de abrir outro?")
            if resposta is True:  # Sim, quer salvar
                if not self._salvar_projeto():  # Tenta salvar, se falhar cancela a operação
                    return  # Não abre novo projeto se o salvamento falhar
            elif resposta is False:  # Não, não quer salvar
                pass  # Continua para abrir o novo projeto
            else:  # Cancelar
                return  # Aborta a operação de abrir projeto

        # Abre um diálogo para o usuário selecionar o arquivo do projeto
        caminho_arquivo = filedialog.askopenfilename(
            defaultextension=".ei",  # Extensão padrão
            filetypes=["Arquivos Emergy Insight", "*.ei", "Todos"])

    # Método para iniciar o loop principal da interface gráfica.
    def rodar(self):
        """Inicia o loop principal da aplicação gráfica."""
        # Adicione este print
        print("InterfaceUsuario.rodar() iniciado. Entrando no mainloop()...")
        self.root.mainloop()
        # Adicione este print (este só será exibido DEPOIS que a janela for fechada)
        print("InterfaceUsuario.rodar() saiu do mainloop(). Aplicação encerrada.")

    # --- Ponto de Entrada da Aplicação (simulado) ---
#
# if __name__ == "__main__":
#     # Adicione este print
#     print("Bloco __main__ iniciado.")
#     try:
#         # Tenta criar uma janela Tkinter. Se falhar (ex: sem display), levanta TclError.
#         # Vamos manter este teste, mas adicionaremos prints em volta dele.
#         print("Tentando criar janela temporária para teste de display...")
#         temp_root = tk.Tk()
#         temp_root.destroy()  # Destrói a janela temporária imediatamente
#         print("Janela temporária criada e destruída com sucesso.")
#
#         # Se chegou aqui, parece que há um display gráfico.
#         print("Criando instância da InterfaceUsuario...")
#         app = InterfaceUsuario()
#         print("Instância da InterfaceUsuario criada.")
#
#         print("Chamando app.rodar()...")
#         app.rodar()
#         print("Chamada a app.rodar() retornou.")
#
#     except tk.TclError:
#         print("Erro: Não foi possível inicializar o ambiente gráfico (Tkinter).")
#         print("Certifique-se de estar rodando em um ambiente com um display gráfico disponível.")
#         print("Em alguns ambientes de servidor ou containers, isso pode não ser possível.")
#         print("Para executar os testes sem GUI, use 'python -m unittest ...' a partir do terminal.")
#     except Exception as e:
#         # Capture outras exceções que possam ocorrer antes ou durante o mainloop
#         print(f"Ocorreu um erro inesperado antes ou durante a execução da GUI: {e}")
#         import traceback
#         traceback.print_exc()  # Imprime o traceback completo do erro
#
#     # Adicione este print
#     print("Fim da execução do script.")
# UC01: Gerenciar Projeto - Fechar Projeto
    def _fechar_projeto(self):
        """Fecha o projeto atual, perguntando se deseja salvar antes."""
        print("_fechar_projeto chamado.") # Print para depuração
        if not self.projeto_atual or self.projeto_atual.status == "Fechado":
            messagebox.showinfo("Fechar Projeto", "Nenhum projeto aberto para fechar.")
            self._atualizar_status("Tentativa de fechar sem projeto aberto.")
            return

        # Verifica se o projeto tem alterações não salvas (simplificada: se o status não é 'Salvo')
        # Uma implementação robusta teria uma flag 'modificado'.
        # Consideramos 'Novo', 'Rede Associada', 'Resultados Calculados' como estados não salvos,
        # a menos que seja um projeto novo sem nome de arquivo ainda.
        needs_saving = False
        if self.projeto_atual.status != "Salvo":
             # Se o status não é 'Salvo', consideramos que precisa salvar,
             # a menos que seja um projeto 'Novo' que ainda não foi salvo (caminho_arquivo is None).
             # Se o status é 'Novo' E já tem um caminho_arquivo, significa que foi carregado mas não salvo.
             if self.projeto_atual.status == "Novo" and self.projeto_atual.caminho_arquivo is None:
                  needs_saving = False # Projeto novo, nunca salvo, não precisa perguntar pra salvar *este*
             else:
                  needs_saving = True # Outros estados implicam que pode haver alterações não salvas

        if needs_saving:
             resposta = messagebox.askyesnocancel("Salvar Projeto?", f"Projeto '{self.projeto_atual.nome}' não salvo. Deseja salvar antes de fechar?")
             if resposta is True: # Sim, quer salvar
                 if not self._salvar_projeto(): # Tenta salvar, se falhar cancela o fechamento
                     self._atualizar_status("Fechamento cancelado: falha ao salvar projeto.")
                     return
             elif resposta is False: # Não, não quer salvar
                 pass # Continua para fechar
             else: # Cancelar
                 self._atualizar_status("Fechamento cancelado pelo usuário.")
                 return # Aborta o fechamento

        # Fecha o projeto usando o método do objeto ProjetoAnalise
        try:
             self.projeto_atual.fechar()
             # Atualiza a interface para refletir o estado sem projeto
             self._atualizar_interface_projeto()
             self._atualizar_status("Projeto fechado.")
             messagebox.showinfo("Projeto Fechado", "Projeto fechado com sucesso.")
        except Exception as e:
             messagebox.showerror("Erro ao Fechar", f"Erro ao fechar projeto: {e}")
             self._atualizar_status(f"Erro ao fechar projeto: {e}")


    # UC02: Importar Dados LCI
    def _importar_dados_lci(self):
        """Inicia o processo de importação de dados LCI."""
        print("_importar_dados_lci chamado.") # Print para depuração
        if not self.projeto_atual or self.projeto_atual.status == "Fechado":
            messagebox.showwarning("Importar Dados", "Nenhum projeto aberto. Crie ou abra um projeto primeiro.")
            self._atualizar_status("Tentativa de importar sem projeto aberto.")
            return

        # Implementação simplificada: assume tipo CSV e pede o caminho do arquivo.
        # Em uma versão mais avançada, perguntaria o tipo primeiro.
        caminho_arquivo_lci = filedialog.askopenfilename(
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            title="Selecionar Arquivo de Dados LCI (CSV)"
        )

        if not caminho_arquivo_lci: # Usuário cancelou
            self._atualizar_status("Importação LCI cancelada pelo usuário.")
            return

        self._atualizar_status(f"Importando dados LCI de: {caminho_arquivo_lci}...")

        # Cria uma instância de BaseDadosLCI para o arquivo selecionado
        base_lci = BaseDadosLCI(tipo="CSV", conexao_info=caminho_arquivo_lci)
        # Cria uma nova RedeProcessos para associar ao projeto
        nova_rede = RedeProcessos()

        # Tenta importar os dados para a nova rede
        try:
            importacao_sucesso = base_lci.importar_para_rede(nova_rede)

            if importacao_sucesso:
                # Associa a rede populada ao projeto atual
                self.projeto_atual.associar_rede(nova_rede)
                self._atualizar_interface_projeto() # Atualiza resumo da rede e status
                self._atualizar_status("Importação LCI concluída com sucesso.")
                messagebox.showinfo("Importação Concluída", f"Dados LCI importados ({len(nova_rede.lista_processos)} processos, {len(nova_rede.lista_fluxos)} fluxos) e rede de processos criada.")
            else:
                # Se falhar, a BaseDadosLCI já deve ter imprimido mensagens de erro no console.
                messagebox.showerror("Erro na Importação", "Falha ao importar dados LCI. Verifique o formato do arquivo ou console para detalhes.")
                self._atualizar_status("Falha na importação de dados LCI.")
                # Em caso de falha, é melhor não associar uma rede incompleta/vazia, ou garantir que a rede esteja None.
                self.projeto_atual.associar_rede(None)
                self._atualizar_interface_projeto() # Limpa o resumo da rede


        except Exception as e:
             messagebox.showerror("Erro Inesperado na Importação", f"Ocorreu um erro inesperado durante a importação: {e}\nDetalhes: {e}")
             self._atualizar_status(f"Erro inesperado na importação: {e}")
             self.projeto_atual.associar_rede(None)
             self._atualizar_interface_projeto()


    # UC03: Gerenciar Rede de Processos - Visualizar Rede
    def _visualizar_rede(self):
        """Exibe um resumo ou detalhes da rede de processos atual na área de resultados."""
        print("_visualizar_rede chamado.") # Print para depuração
        if not self.projeto_atual or not self.projeto_atual.rede_processos:
            messagebox.showwarning("Visualizar Rede", "Nenhum projeto com rede de processos associada.")
            self._atualizar_status("Tentativa de visualizar rede sem dados.")
            return

        rede = self.projeto_atual.rede_processos
        texto_rede = f"--- Rede de Processos ({self.projeto_atual.nome}) ---\n\n"
        texto_rede += f"Total de Processos: {len(rede.lista_processos)}\n"
        texto_rede += f"Total de Fluxos: {len(rede.lista_fluxos)}\n\n"

        # Exibe os processos e seus IDs
        texto_rede += "Processos:\n"
        if rede.lista_processos:
            for i, p in enumerate(rede.lista_processos):
                texto_rede += f"  {i+1}. ID: {p.id}, Nome: {p.nome}\n"
        else:
             texto_rede += "  (Nenhum processo)\n"

        # Exibe os fluxos e suas conexões (simplificado)
        texto_rede += "\nFluxos:\n"
        if rede.lista_fluxos:
            for i, f in enumerate(rede.lista_fluxos):
                origem_id = f.origem.id if f.origem else "Sistema Exterior"
                destino_id = f.destino.id if f.destino else "Sistema Exterior"
                # Limita a quantidade de texto na linha para evitar quebras excessivas
                fluxo_info = f"  {i+1}. ID: {f.id}, Nome: {f.nome}, Tipo: {f.tipo}, Qtd: {f.quantidade} {f.unidade}, De: {origem_id}, Para: {destino_id}"
                if len(fluxo_info) > 100: # Limite arbitrário para quebra de linha no print
                     fluxo_info = fluxo_info[:97] + "..."
                texto_rede += fluxo_info + "\n"
        else:
             texto_rede += "  (Nenhum fluxo)\n"


        self._exibir_na_area_resultados(texto_rede)
        self._atualizar_status("Visualizando rede de processos.")

    # UC04: Definir Parâmetros de Cálculo
    def _definir_parametros_calculo(self):
        """Abre um diálogo ou janela para o usuário definir os parâmetros de cálculo emergético."""
        print("_definir_parametros_calculo chamado.") # Print para depuração
        if not self.projeto_atual:
             messagebox.showwarning("Definir Parâmetros", "Nenhum projeto aberto.")
             self._atualizar_status("Tentativa de definir parâmetros sem projeto aberto.")
             return

        # Cria uma instância de ParametrosCalculo se o projeto ainda não tiver uma
        if not self.projeto_atual.parametros_calculo:
            self.projeto_atual.associar_parametros(ParametrosCalculo())
            print("Nova instância de ParametrosCalculo criada e associada.") # Print para depuração
        else:
             print("Utilizando instância existente de ParametrosCalculo.") # Print para depuração


        # --- Implementação simplificada de um diálogo para parâmetros ---
        # Em uma aplicação real, esta seria uma janela mais complexa com Treeview para UEVs etc.
        # Usaremos simpledialog para a fronteira e uma simulação/preenchimento básico para UEVs/Índices.

        # Diálogo para a Fronteira do Sistema
        fronteira_atual = self.projeto_atual.parametros_calculo.fronteira_sistema if self.projeto_atual.parametros_calculo.fronteira_sistema else ""
        nova_fronteira = simpledialog.askstring(
            "Parâmetros de Cálculo",
            "Defina a Fronteira do Sistema:",
            initialvalue=fronteira_atual
        )
        if nova_fronteira is not None: # Usuário não cancelou
            self.projeto_atual.parametros_calculo.set_fronteira(nova_fronteira.strip())
            self._atualizar_status("Fronteira do sistema definida.")
            print(f"Fronteira definida: {self.projeto_atual.parametros_calculo.fronteira_sistema}") # Print para depuração
        else:
             self._atualizar_status("Definição de fronteira cancelada.")
             # Opcional: se cancelar a fronteira, podemos perguntar se quer manter os outros parâmetros.
             # Por enquanto, apenas sai do método.
             return # Não continua se a fronteira foi cancelada


        # --- Simulação de Gerenciamento de UEVs e Índices ---
        # Nesta versão básica, informamos ao usuário que UEVs e índices padrão serão usados
        # ou que eles precisariam ser gerenciados em outra parte.
        # Para garantir que o cálculo funcione no teste de integração e no fluxo da GUI,
        # vamos adicionar alguns UEVs e índices comuns à instância de ParametrosCalculo
        # associada ao projeto, caso ela esteja vazia após a criação ou carregamento.
        print("Verificando e preenchendo UEVs e índices padrão se necessário...") # Print para depuração

        # Adiciona UEVs padrão se a base estiver vazia
        if not self.projeto_atual.parametros_calculo.base_uevs:
            print("Base de UEVs vazia. Adicionando UEVs padrão.") # Print para depuração
            # Estes são exemplos. Em um sistema real, viriam de uma base de dados UEV.
            self.projeto_atual.parametros_calculo.adicionar_uev("Recurso Primario", 1.0e5)
            self.projeto_atual.parametros_calculo.adicionar_uev("Serviço", 5.0e4)
            self.projeto_atual.parametros_calculo.adicionar_uev("Energia", 1.0e6)
            self.projeto_atual.parametros_calculo.adicionar_uev("Recurso Renovável", 1.0e3)
            self.projeto_atual.parametros_calculo.adicionar_uev("Recurso Não Renovável", 1.0e5)
            self.projeto_atual.parametros_calculo.adicionar_uev("Material", 8.0e3) # Exemplo para o tipo 'Material'
            self.projeto_atual.parametros_calculo.adicionar_uev("Produto", 1.0) # UEV de referência para produtos finais (pode variar)
            self.projeto_atual.parametros_calculo.adicionar_uev("Resíduo", 0.0) # Resíduos geralmente têm UEV 0 no cálculo de input primário

        print(f"UEVs na base: {self.projeto_atual.parametros_calculo.base_uevs}") # Print para depuração

        # Define índices padrão se a lista estiver vazia
        if not self.projeto_atual.parametros_calculo.indices_selecionados:
            print("Lista de índices selecionados vazia. Adicionando índices padrão.") # Print para depuração
            self.projeto_atual.parametros_calculo.indices_selecionados = ["NEYR", "ELR", "ESI"]

        print(f"Índices selecionados: {self.projeto_atual.parametros_calculo.indices_selecionados}") # Print para depuração


        messagebox.showinfo(
            "Parâmetros Definidos (Básico)",
            f"A fronteira do sistema foi definida como: '{self.projeto_atual.parametros_calculo.fronteira_sistema}'.\n"
            "UEVs padrão foram adicionados à base (se vazia) e índices padrão selecionados.\n\n"
            "Em uma versão completa, o gerenciamento de UEVs e a seleção de índices\n"
            "seriam mais interativos aqui."
        )

        self._atualizar_interface_projeto() # Atualiza status, pode mostrar q parâmetros estão prontos


    # UC05: Executar Cálculo Emergético
    def _executar_calculo(self):
        """Executa o cálculo emergético utilizando a rede e parâmetros do projeto atual."""
        print("_executar_calculo chamado.") # Print para depuração
        if not self.projeto_atual or self.projeto_atual.status == "Fechado":
             messagebox.showwarning("Executar Cálculo", "Nenhum projeto aberto.")
             self._atualizar_status("Tentativa de cálculo sem projeto aberto.")
             return

        if not self.projeto_atual.rede_processos:
            messagebox.showwarning("Executar Cálculo", "O projeto não possui uma rede de processos. Importe os dados LCI primeiro.")
            self._atualizar_status("Tentativa de cálculo sem rede.")
            return

        if not self.projeto_atual.parametros_calculo:
            messagebox.showwarning("Executar Cálculo", "Os parâmetros de cálculo não foram definidos.")
            self._atualizar_status("Tentativa de cálculo sem parâmetros.")
            return

        # Validação adicional: verifica se os UEVs necessários para fluxos de entrada primários existem
        fluxos_entrada_primaria = [f for f in self.projeto_atual.rede_processos.lista_fluxos if f.origem is None]
        tipos_entrada_sem_uev = set()
        for fluxo in fluxos_entrada_primaria:
            if self.projeto_atual.parametros_calculo.get_uev(fluxo.tipo) is None:
                tipos_entrada_sem_uev.add(fluxo.tipo)

        if tipos_entrada_sem_uev:
             messagebox.showwarning(
                 "Executar Cálculo",
                 f"Os UEVs para os seguintes tipos de fluxo de entrada primários não foram definidos:\n{', '.join(tipos_entrada_sem_uev)}\n"
                 "Por favor, defina os parâmetros de cálculo e adicione os UEVs necessários antes de executar."
             )
             self._atualizar_status("Cálculo cancelado: UEVs faltando para entradas primárias.")
             return # Não executa o cálculo se UEVs essenciais estiverem faltando

        self._atualizar_status("Executando cálculo emergético...")
        self.root.config(cursor="wait") # Muda o cursor para indicar que está processando

        try:
            # Chama o motor de cálculo
            print("Chamando motor_calculo.executar()...") # Print para depuração
            resultado = self.motor_calculo.executar(self.projeto_atual.rede_processos, self.projeto_atual.parametros_calculo)
            print("motor_calculo.executar() concluído.") # Print para depuração

            # Associa o resultado ao projeto
            self.projeto_atual.associar_resultados(resultado)
            self._atualizar_interface_projeto() # Atualiza status (para 'Resultados Calculados')
            self._atualizar_status("Cálculo emergético concluído.")
            messagebox.showinfo("Cálculo Concluído", "O cálculo emergético foi concluído com sucesso. Você pode visualizar os resultados.")

        except Exception as e:
            messagebox.showerror("Erro no Cálculo", f"Ocorreu um erro durante o cálculo: {e}\nDetalhes: {e}")
            self._atualizar_status(f"Erro no cálculo: {e}")
        finally:
             self.root.config(cursor="") # Restaura o cursor padrão


    # UC06: Visualizar Resultados da Análise
    def _visualizar_resultados(self):
        """Exibe os resultados da análise (tabelas, diagramas) na interface."""
        print("_visualizar_resultados chamado.") # Print para depuração
        if not self.projeto_atual or not self.projeto_atual.resultado:
            messagebox.showwarning("Visualizar Resultados", "Nenhum resultado de análise disponível. Execute o cálculo primeiro.")
            self._atualizar_status("Tentativa de visualizar resultados sem dados.")
            return

        resultado = self.projeto_atual.resultado
        texto_resultados = f"--- Resultados da Análise Emergética ({self.projeto_atual.nome}) ---\n\n"
        texto_resultados += f"Fronteira do Sistema Analisado: {self.projeto_atual.parametros_calculo.fronteira_sistema if self.projeto_atual.parametros_calculo else 'Não Definida'}\n\n"
        texto_resultados += f"Emergia Total do Sistema (Inputs Primários): {resultado.emergia_total_sistema:.4e} sej\n\n"

        # Exibindo a tabela de fluxos (usando representação string do DataFrame do pandas)
        texto_resultados += "--- Tabela Detalhada de Fluxos e Resultados ---\n"
        # Verifica se resultado.tabela_fluxos_emergia é um DataFrame do pandas
        if isinstance(resultado.tabela_fluxos_emergia, pd.DataFrame) and not resultado.tabela_fluxos_emergia.empty:
             # Converte o DataFrame para uma string formatada (pode usar to_string() ou similar)
             # to_string() é bom para exibir no console ou Text widget
             texto_resultados += resultado.tabela_fluxos_emergia.to_string(index=False) + "\n"
        elif isinstance(resultado.tabela_fluxos_emergia, str): # Se for a string placeholder ou erro
             texto_resultados += resultado.tabela_fluxos_emergia + "\n"
        else:
            texto_resultados += "  Dados da tabela de fluxos não disponíveis ou em formato inesperado.\n"


        # Exibindo a tabela de índices (usando representação string do DataFrame do pandas)
        texto_resultados += "\n--- Tabela de Índices Emergéticos ---\n"
        # Verifica se resultado.tabela_indices é um DataFrame do pandas
        if isinstance(resultado.tabela_indices, pd.DataFrame) and not resultado.tabela_indices.empty:
             texto_resultados += resultado.tabela_indices.to_string(index=False) + "\n"
        elif isinstance(resultado.tabela_indices, str): # Se for a string placeholder ou erro
             texto_resultados += resultado.tabela_indices + "\n"
        else:
            texto_resultados += "  Dados da tabela de índices não disponíveis ou em formato inesperado.\n"

        # Exibindo o diagrama (placeholder)
        texto_resultados += "\n--- Diagrama Emergético ---\n"
        if resultado.diagrama_emergia:
            texto_resultados += f"  [Representação do Diagrama: {resultado.diagrama_emergia}]\n"
            # Em uma GUI real, aqui você exibiria uma imagem gerada ou renderizaria o diagrama
        else:
            texto_resultados += "  Diagrama não gerado ou disponível.\n"


        self._exibir_na_area_resultados(texto_resultados)
        self._atualizar_status("Visualizando resultados da análise.")

    # UC07: Gerar Relatório de Análise
    def _gerar_relatorio(self):
        """Gera um relatório da análise em um formato selecionado."""
        print("_gerar_relatorio chamado.") # Print para depuração
        if not self.projeto_atual or not self.projeto_atual.resultado:
            messagebox.showwarning("Gerar Relatório", "Nenhum resultado de análise disponível para gerar relatório.")
            self._atualizar_status("Tentativa de gerar relatório sem resultados.")
            return

        # Implementação simplificada: apenas salva os resultados em TXT ou CSV.
        # Em uma versão real, haveria opções de formato (PDF) e conteúdo.
        formato_relatorio = simpledialog.askstring(
            "Gerar Relatório",
            "Digite o formato do relatório (TXT ou CSV para tabelas):",
            initialvalue="TXT"
        )

        if not formato_relatorio:
            self._atualizar_status("Geração de relatório cancelada pelo usuário.")
            return

        formato_relatorio = formato_relatorio.upper()

        if formato_relatorio not in ["TXT", "CSV"]:
             messagebox.showwarning("Gerar Relatório", f"Formato '{formato_relatorio}' não suportado nesta versão. Escolha TXT ou CSV.")
             self._atualizar_status("Formato de relatório não suportado.")
             return

        # Diálogo para salvar o arquivo
        caminho_salvar_relatorio = filedialog.asksaveasfilename(
            defaultextension=f".{formato_relatorio.lower()}",
            filetypes=[(f"Arquivos {formato_relatorio}", f"*.{formato_relatorio.lower()}"), ("Todos os arquivos", "*.*")],
            title="Salvar Relatório de Análise",
            initialfile=f"{self.projeto_atual.nome.replace(' ', '_')}_relatorio.{formato_relatorio.lower()}" if self.projeto_atual and self.projeto_atual.nome else "relatorio_emergy.txt" # Sugere nome
        )

        if not caminho_salvar_relatorio:
            self._atualizar_status("Geração de relatório cancelada pelo usuário.")
            return

        self._atualizar_status(f"Gerando relatório em formato {formato_relatorio} para: {caminho_salvar_relatorio}...")

        try:
            # Lógica para formatar e salvar o relatório
            with open(caminho_salvar_relatorio, 'w', encoding='utf-8') as f:
                f.write(f"Relatório de Análise Emergética - Projeto: {self.projeto_atual.nome}\n")
                f.write(f"Descrição: {self.projeto_atual.descricao}\n")
                f.write(f"Fronteira do Sistema: {self.projeto_atual.parametros_calculo.fronteira_sistema if self.projeto_atual.parametros_calculo else 'Não Definida'}\n")
                f.write(f"Data/Hora da Geração: {time.ctime()}\n\n") # Adiciona timestamp
                f.write(f"Emergia Total do Sistema (Inputs Primários): {self.projeto_atual.resultado.emergia_total_sistema:.4e} sej\n\n")

                if formato_relatorio == "TXT":
                    # Escreve tabelas em formato de texto simples (usando representação string do DataFrame)
                    f.write("--- Tabela Detalhada de Fluxos e Resultados ---\n")
                    if isinstance(self.projeto_atual.resultado.tabela_fluxos_emergia, pd.DataFrame):
                         f.write(self.projeto_atual.resultado.tabela_fluxos_emergia.to_string(index=False) + "\n")
                    else:
                        f.write("Dados da tabela de fluxos não disponíveis.\n")

                    f.write("\n--- Tabela de Índices Emergéticos ---\n")
                    if isinstance(self.projeto_atual.resultado.tabela_indices, pd.DataFrame):
                         f.write(self.projeto_atual.resultado.tabela_indices.to_string(index=False) + "\n")
                    else:
                        f.write("Dados da tabela de índices não disponíveis.\n")

                    f.write("\n--- Diagrama Emergético ---\n")
                    if self.projeto_atual.resultado.diagrama_emergia:
                        f.write(f"[Representação do Diagrama: {self.projeto_atual.resultado.diagrama_emergia}]\n")
                    else:
                        f.write("Diagrama não gerado ou disponível.\n")

                elif formato_relatorio == "CSV":
                    # Escreve tabelas em formato CSV
                    # Tabela de Fluxos
                    f.write("--- Tabela Detalhada de Fluxos e Resultados ---\n")
                    if isinstance(self.projeto_atual.resultado.tabela_fluxos_emergia, pd.DataFrame):
                         # Usa to_csv() do pandas
                         self.projeto_atual.resultado.tabela_fluxos_emergia.to_csv(f, index=False)
                    else:
                         f.write("Erro: Dados da tabela de fluxos não são um DataFrame.\n") # Indica erro no arquivo

                    f.write("\n--- Tabela de Índices Emergéticos ---\n")
                    if isinstance(self.projeto_atual.resultado.tabela_indices, pd.DataFrame):
                         # Usa to_csv() do pandas
                         self.projeto_atual.resultado.tabela_indices.to_csv(f, index=False)
                    else:
                         f.write("Erro: Dados da tabela de índices não são um DataFrame.\n") # Indica erro no arquivo

                    f.write("\n--- Diagrama Emergético ---") # Apenas título em CSV
                    if self.projeto_atual.resultado.diagrama_emergia:
                         f.write(f"\nRepresentação do Diagrama: {self.projeto_atual.resultado.diagrama_emergia}\n")


            self._atualizar_status(f"Relatório gerado com sucesso em: {caminho_salvar_relatorio}")
            messagebox.showinfo("Relatório Gerado", f"Relatório salvo em:\n{caminho_salvar_relatorio}")
            print(f"Relatório gerado em: {caminho_salvar_relatorio}") # Print para depuração


        except Exception as e:
            messagebox.showerror("Erro ao Gerar Relatório", f"Ocorreu um erro ao gerar o relatório: {e}\nDetalhes: {e}")
            self._atualizar_status(f"Erro ao gerar relatório: {e}")


    # --- Métodos de Atualização da Interface ---

    # Método para atualizar os labels de informações do projeto e resumo da rede.
    def _atualizar_interface_projeto(self):
        """Atualiza os elementos da GUI com as informações do projeto atual."""
        print("_atualizar_interface_projeto chamado.") # Print para depuração
        if self.projeto_atual and self.projeto_atual.status != "Fechado":
            self.lbl_nome_projeto.config(text=f"Nome: {self.projeto_atual.nome}")
            self.lbl_descricao_projeto.config(text=f"Descrição: {self.projeto_atual.descricao}")
            self.lbl_status_projeto.config(text=f"Status: {self.projeto_atual.status}")

            # Atualiza resumo da rede se existir
            if self.projeto_atual.rede_processos:
                self.lbl_num_processos.config(text=f"Processos: {len(self.projeto_atual.rede_processos.lista_processos)}")
                self.lbl_num_fluxos.config(text=f"Fluxos: {len(self.projeto_atual.rede_processos.lista_fluxos)}")
                print(f"Atualizado resumo da rede: {len(self.projeto_atual.rede_processos.lista_processos)} processos, {len(self.projeto_atual.rede_processos.lista_fluxos)} fluxos.") # Print para depuração
            else:
                self.lbl_num_processos.config(text="Processos: 0")
                self.lbl_num_fluxos.config(text="Fluxos: 0")
                print("Resumo da rede limpo (sem rede associada).") # Print para depuração


            # Limpa a área de resultados quando um novo projeto é carregado/criado/fechado
            self._exibir_na_area_resultados("")
            print("Área de resultados limpa.") # Print para depuração

        else: # Se não há projeto aberto ou está fechado
            print("Projeto fechado ou nulo. Limpando interface.") # Print para depuração
            self.lbl_nome_projeto.config(text="Nome: ")
            self.lbl_descricao_projeto.config(text="Descrição: ")
            self.lbl_status_projeto.config(text="Status: Nenhum projeto aberto")
            self.lbl_num_processos.config(text="Processos: 0")
            self.lbl_num_fluxos.config(text="Fluxos: 0")
            self._exibir_na_area_resultados("") # Limpa a área de resultados


    # Método para iniciar o loop principal da interface gráfica.
    def rodar(self):
        """Inicia o loop principal da aplicação gráfica."""
        # Adicione este print
        print("InterfaceUsuario.rodar() iniciado. Entrando no mainloop()...")
        self.root.mainloop()
        # Adicione este print (este só será exibido DEPOIS que a janela for fechada)
        print("InterfaceUsuario.rodar() saiu do mainloop(). Aplicação encerrada.")


# --- Ponto de Entrada da Aplicação ---
# Este bloco é executado quando o script interface_usuario.py é rodado diretamente
# usando 'python -m emergy_insight.interface.interface_usuario'

if __name__ == "__main__":
    # Adicione este print
    print("Bloco __main__ iniciado.")
    # Tenta criar uma janela Tkinter para verificar se o display está disponível
    # e se o Tkinter está funcionando corretamente antes de iniciar a aplicação principal.
    try:
        print("Tentando criar janela temporária para teste de display...") # Print para depuração
        # Cria uma janela Tkinter. Se o ambiente gráfico não estiver disponível,
        # isso geralmente levantará uma exceção (tk.TclError ou similar).
        temp_root = tk.Tk()
        temp_root.update() # Tenta processar eventos para verificar o display
        temp_root.destroy() # Destrói a janela temporária imediatamente
        print("Janela temporária criada, atualizada e destruída com sucesso.") # Print para depuração

        # Se chegou aqui sem exceção, parece que há um display gráfico disponível.
        print("Criando instância da InterfaceUsuario principal...") # Print para depuração
        app = InterfaceUsuario()
        print("Instância da InterfaceUsuario principal criada.") # Print para depuração

        print("Chamando app.rodar()... (Entrando no loop principal da GUI)") # Print para depuração
        app.rodar() # Inicia o loop principal da GUI

        print("Chamada a app.rodar() retornou (loop principal encerrado).") # Print para depuração

    except tk.TclError as e:
        # Captura o erro específico do Tkinter se o display não puder ser inicializado.
        print(f"Erro: Não foi possível inicializar o ambiente gráfico (Tkinter: {e}).")
        print("Certifique-se de estar rodando em um ambiente com um display gráfico disponível (ex: não via SSH sem X11 forwarding).")
        print("Pode ser necessário instalar pacotes de desenvolvimento Tcl/Tk no seu sistema operacional e recriar o ambiente virtual.")
        print("Para executar os testes (sem GUI), use 'python -m unittest ...' a partir do terminal.")
    except Exception as e:
        # Captura quaisquer outras exceções inesperadas que possam ocorrer durante a inicialização.
        print(f"Ocorreu um erro inesperado antes ou durante a execução da GUI: {e}")
        # Imprime o traceback completo para ajudar a identificar a causa do erro.
        import traceback
        traceback.print_exc()

    # Adicione este print para indicar o fim real da execução do script.
    print("Fim da execução do script interface_usuario.py")
