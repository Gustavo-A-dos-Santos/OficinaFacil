# OficinaFácil: Itens 8 a 11 do TCD (Segunda e Terceira Partes)

Mesmo conteúdo do documento das Partes 2 e 3, revisado em 07/12/2026 e conferido com o sistema. Como os testes foram feitos e o resultado da última execução: [testes/COMO_FOI_TESTADO.md](testes/COMO_FOI_TESTADO.md).

O OficinaFácil, sistema de gestão de ordens de serviço (OS) de oficina mecânica, está implementado em Python e PySide6 e foi aprovado nos 59 testes automatizados executados em 07/12/2026: 49 de regras, integração e rede (unittest) e 10 pela interface (pytest-qt). Este texto cobre a Segunda Parte (itens 8 e 9) e a Terceira Parte (itens 10 e 11) do TCD de Engenharia de Software 3 (IFTM Patrocínio). As referências marcadas com \* apontam para figuras e quadros da Primeira Parte.

# Segunda Parte

## 8. Apresente os materiais para o desenvolvimento do TCD

O OficinaFácil é um sistema cliente-servidor para a rede local da oficina. Um computador é o servidor central: guarda o banco SQLite e os backups e aplica as regras de negócio. Os demais são estações de trabalho (balcão, oficina, gerência), com a interface gráfica. Tudo é feito em Python e na sua biblioteca padrão (PYTHON SOFTWARE FOUNDATION, 2025), mais uma biblioteca externa, a PySide6 (Qt), usada só nas estações (THE QT COMPANY, 2025). O código implementa os 35 requisitos funcionais (RF01 a RF35), as dez regras de negócio (RN01 a RN10) e as 14 tabelas do modelo de dados (Quadro 29\*).

### a. Linguagens de programação

**Quadro 1 - Linguagens de programação.**

| Linguagem | Uso no sistema |
| --- | --- |
| Python 3 (desenvolvido e testado na versão 3.14; funciona a partir da 3.10) | Todo o sistema: interface gráfica, servidor, regras de negócio, persistência e testes automatizados. |
| SQL (dialeto do SQLite) | Criação das 14 tabelas, com chaves primárias e estrangeiras, e consultas parametrizadas. |

Só a PySide6 precisa ser instalada, e só nas estações. O servidor usa apenas o que já vem com o Python.

**Quadro 2 - Bibliotecas usadas no sistema.**

| Biblioteca | Função no sistema |
| --- | --- |
| PySide6 6.11 (Qt for Python, licença LGPL v3) | Interface gráfica: janelas, menu lateral, tabelas, formulários, tema claro e escuro e ícones (RNF01, RNF13). Junto vão a fonte Inter (licença OFL) e os ícones Lucide (licença ISC). |
| sqlite3 | Banco relacional embutido no arquivo oficinafacil.db, no servidor, com transações e backup (RNF05, RNF06). |
| http.server e threading | Servidor central: recebe as chamadas das estações e atende cada uma numa linha de execução própria (RNF15). |
| urllib e json | Estações: enviam cada chamada ao servidor e recebem a resposta em JSON. |
| secrets e ipaddress | Chave de sessão de cada login e recusa de endereços fora da rede local (RNF03, RNF15). |
| hashlib e hmac | Hash das senhas com PBKDF2-SHA256 e sal aleatório (RNF03). |
| datetime | Data e hora do histórico de status, dos orçamentos e dos pagamentos (RNF09). |
| functools | Decorador que executa cada operação como transação e a desfaz em caso de erro (RNF06). |
| unittest | Testes automatizados unitários, de integração e não funcionais (item 10). |
| pytest e pytest-qt (só no computador de desenvolvimento) | Execução de todos os testes e automação dos testes de interface (item 10). |

O código é orientado a objetos e segue as camadas do diagrama de componentes (Figura 20\*), com um pacote para cada pacote do diagrama de pacotes (Figura 21\*). As telas chamam os controladores pelo pacote de comunicação; cada controlador aplica as regras de negócio e usa os serviços e os DAOs. Os DAOs fazem o CRUD com consultas parametrizadas e devolvem objetos do modelo.

**Quadro 3 - Camadas do diagrama de componentes e pacotes do código.**

| Camada | Pacote ou arquivo | Conteúdo |
| --- | --- | --- |
| Apresentação | oficinafacil/apresentacao | App, TelaLogin, TelaPrincipal (menu lateral e páginas), JanelaOS, diálogos, o design system (tema.py) e os componentes, em PySide6. |
| Comunicação | oficinafacil/comunicacao | Protocolo HTTP/JSON, ServidorAplicacao (lado do servidor) e ControladoresRemotos (lado da estação), com sessão e recusa de endereços fora da rede local. |
| Controle | oficinafacil/controle | AuthController, CadastroController, OSController, OrcamentoController, PecasComprasController, PagamentoController e RelatorioController, com a transação de cada operação (RNF06) e a mudança de status (RF12). |
| Serviços | oficinafacil/servico | ServicoSeguranca, ServicoOrcamento, ServicoEstoque, ServicoNotificacao e ServicoRelatorio, que monta os PDF com o módulo pdf.py (DocumentoPDF). |
| Persistência | oficinafacil/persistencia | Conexao (14 tabelas, dados iniciais e backup) e os DAOs UsuarioDAO, ClienteVeiculoDAO, OrdemServicoDAO, OrcamentoDAO, EstoqueDAO e PagamentoDAO. |
| Modelo | oficinafacil/modelo | Classes de domínio nos módulos cadastro, catalogo e atendimento, com as enumerações StatusOS, Perfil, SituacaoOrcamento e SituacaoCompra. |
| Inicialização do servidor | servidor.py | Abre o banco, faz o backup do dia e atende as estações. |
| Inicialização da estação | main.py | Abre a interface gráfica, com a tela de login. |
| Testes | tests/ | Testes automatizados (item 10). |

### b. Ambientes de desenvolvimento

**Quadro 4 - Ambientes e ferramentas de desenvolvimento.**

| Ferramenta | Uso |
| --- | --- |
| Windows 11 Pro e Linux | Sistemas operacionais de desenvolvimento e de testes. |
| Python 3.14 e IDLE | Interpretador e ambiente básico de edição e execução. |
| PyCharm Professional 2026.3 | Edição, depuração e execução, com o ambiente virtual (.venv) do projeto e as configurações Servidor, Estação, Sistema completo, Testes, Testes de interface e Todos os testes. |
| Visual Studio Code | Edição do código e execução dos testes. |
| DB Browser for SQLite (opcional) | Inspeção do arquivo oficinafacil.db durante os testes. |
| Git e GitHub | Versionamento e entrega do código (item 9b). |
| Astah UML 12 e HEFLO | Modelagem UML e BPMN da Primeira Parte. |

### c. Manual de Instalação do sistema desenvolvido

**Requisitos:** computadores ligados numa rede local (cabo ou Wi-Fi), com endereços privados, por exemplo 192.168.0.x. Em todos, Windows 10 ou 11, Linux ou macOS e Python 3.10 ou mais novo. Um deles é o servidor central e fica ligado durante o expediente. A internet só é usada uma vez em cada estação, para instalar a biblioteca da interface (RNF07, RNF11, RNF15).

1. **Instalar o Python, em todos os computadores.** Baixar o instalador em https://www.python.org/downloads/ e executá-lo. No Windows, marcar “Add python.exe to PATH” antes de clicar em “Install Now”.
2. **Obter o sistema, em todos os computadores.** Baixar o repositório do GitHub (botão “Code”, opção “Download ZIP”) e descompactar, ou usar git clone.
3. **Ligar o servidor central.** No computador escolhido, entrar na pasta sistema e digitar python servidor.py. A janela mostra o endereço das estações, por exemplo 192.168.0.10:8765, e deve ficar aberta. Na primeira vez, o Windows pergunta se o Python pode usar a rede: permitir só em redes privadas. Convém reservar esse endereço no roteador.
4. **Preparar cada estação.** Na pasta sistema, digitar python -m pip install -r requirements.txt (uma vez só). Para abrir o sistema, digitar python main.py ou dar dois cliques em main.py.
5. **Primeiro acesso.** Na tela de login, informar o endereço do servidor, que fica salvo. Na primeira execução, o servidor cria o banco oficinafacil.db, com um usuário de cada perfil (Quadro 5) e alguns itens de catálogo. O gerente deve trocar as senhas na página Usuários no primeiro acesso.
6. **Backup.** A cada dia em que o servidor é ligado, uma cópia do banco vai para a pasta backups, com o nome oficinafacil\_AAAA-MM-DD.db; as 30 mais recentes são mantidas (RNF05). Para restaurar, desligar o servidor e copiar o backup por cima de oficinafacil.db. Recomenda-se copiar a pasta backups para um HD externo ou para a nuvem (Figura 24\*).
7. **Testes (opcional, no computador de desenvolvimento).** Na pasta sistema, digitar python -m pip install -r requirements-dev.txt (uma vez só) e depois python -m pytest -v.

**Quadro 5 - Usuários criados na primeira execução.**

| Login | Senha inicial | Perfil |
| --- | --- | --- |
| gerente | 123 | Gerente |
| atendente | 123 | Atendente |
| mecanico | 123 | Mecânico |

### d. Manual de Usuário

**Entrar e sair.** Abra o sistema na estação, confira o endereço do servidor (só na primeira vez), digite o login e a senha e clique em Entrar (Figura 1). Se aparecer “Sem conexão com o servidor”, confira se o servidor está ligado e se a estação está na rede da oficina. Cada funcionário vê no menu lateral só as páginas do seu perfil (Quadro 6). Para trocar de usuário, clique em Sair, no fim do menu. O interruptor Tema escuro troca entre os temas claro e escuro, e a escolha fica salva.

**Quadro 6 - Páginas do menu para cada perfil.**

| Página | Atendente | Mecânico | Gerente |
| --- | --- | --- | --- |
| Painel | Sim | Sim | Sim |
| Ordens de serviço | Sim | Sim | Sim |
| Clientes e veículos | Sim | Não | Sim |
| Peças e serviços (pesquisa e pedido de compra) | Sim | Sim | Não (usa o Catálogo) |
| Compras (o gerente também compra e recebe) | Sim | Sim | Sim |
| Catálogo, Usuários e Relatórios | Não | Não | Sim |

**Painel.** Para o atendente e o gerente, mostra quantas OS há em cada etapa (RF35). Para todos, mostra a lista “Minhas pendências”: o mecânico vê as OS novas e as sob sua responsabilidade; o gerente, os orçamentos a aprovar e as OS que esperam peças; o atendente, os orçamentos aprovados e os serviços concluídos. Dê dois cliques numa linha para abrir a OS. O painel se atualiza sozinho a cada 30 segundos.

**Janela da OS.** Todas as ações sobre uma OS ficam na barra de ações da janela, e só aparecem os botões permitidos para o perfil e a etapa da OS. Um atendimento completo segue estes passos:

1. **Atendente ou gerente: cadastrar o cliente e o veículo** (na primeira visita). Na página Clientes e veículos, clique em Novo, preencha nome e telefone (o CPF é opcional) e clique em Salvar. Com o cliente selecionado, preencha placa, marca e modelo do lado direito e clique em Salvar.
2. **Atendente ou gerente: abrir a OS.** Na página Ordens de serviço, clique em Nova OS, escolha o cliente e o veículo, confira a quilometragem, escreva o problema relatado e clique em Abrir OS. O mecânico é avisado no painel.
3. **Atendente ou mecânico: classificar.** Use Classificar atendimento. Serviço simples (por exemplo, troca de óleo) vai direto para execução, sem orçamento; avaliação completa segue para o diagnóstico.
4. **Mecânico: registrar o diagnóstico.** Use Registrar diagnóstico, descreva o problema, escolha os serviços e as peças com a quantidade (botão Adicionar) e clique em Confirmar. Revise os itens com Adicionar itens e Remover item e, quando estiver pronto, clique em Enviar orçamento ao gerente. Só então o orçamento é calculado e o gerente é avisado.
5. **Gerente: aprovar o orçamento.** Para mudar um preço, selecione o item e use Alterar valor de item, que cria uma nova versão do orçamento. Depois clique em Aprovar orçamento.
6. **Atendente: apresentar ao cliente.** Exportar orçamento (PDF) gera o arquivo para imprimir ou enviar. Depois use Registrar decisão do cliente. Se o cliente aprovou e há peças, o serviço é liberado ao mecânico; se falta peça, o sistema cria a solicitação de compra. Se o cliente rejeitou, informe o motivo e a OS é cancelada.
7. **Gerente: comprar peças** (só quando falta peça). Na página Compras, selecione a solicitação, clique em Registrar compra e escolha o fornecedor. Quando as peças chegarem, clique em Registrar recebimento: o estoque é atualizado e a OS volta para execução.
8. **Mecânico: executar e concluir.** Use Registrar execução para confirmar os serviços e as peças usados; nesse momento o estoque é baixado. Com orçamento aprovado, não é possível acrescentar itens, porque exigiriam nova aprovação. Para as peças trocadas, use Destinação de resíduo. Por fim, clique em Concluir serviço: o atendente é avisado.
9. **Atendente: avisar, receber e entregar.** Avisar cliente mostra um texto pronto, já copiado para colar no WhatsApp; depois de enviar, confirme o aviso. Quando o cliente pagar, use Registrar pagamento (valor e forma). Por fim, clique em Entregar veículo e encerrar. O sistema não permite a entrega sem o pagamento do valor total.

**Outras funções.** Na página Ordens de serviço, filtre as OS por status, cliente, placa e período. Em qualquer lista, um clique no título da coluna ordena as linhas e o botão direito mostra as ações da linha. Os botões Histórico e Histórico do veículo mostram as OS anteriores do cliente ou do veículo. Na página Peças e serviços, o atendente e o mecânico pesquisam pela descrição (sem acentos) ou pelo código (Figura 12); o interruptor Só peças em falta mostra as peças sem estoque ou abaixo do mínimo.

Qualquer funcionário pode pedir a compra de uma peça, para uma OS ou para repor o estoque, em Solicitar compra (ou com duplo clique na peça) ou em Nova solicitação, na página Compras (Figura 17). Enquanto o pedido está pendente, quem pediu pode alterar a quantidade ou cancelar. Na página Compras (Figura 10), os indicadores mostram quantas solicitações há em cada situação, e os filtros separam por situação, destino, fornecedor, peça, número da OS, período e “Só as minhas”. A aba Histórico de status da OS mostra quem mudou cada etapa e quando. O gerente mantém o catálogo e os usuários e consulta os relatórios; as peças abaixo do estoque mínimo aparecem em vermelho no seu painel.

**Quadro 7 - Mensagens mais comuns do sistema.**

| Mensagem | O que fazer |
| --- | --- |
| Login ou senha inválidos, ou usuário inativo. | Conferir os dados ou pedir ao gerente para reativar o usuário. |
| Sem conexão com o servidor. | Conferir se o servidor está ligado e se a estação está na rede da oficina. |
| A placa ... já está cadastrada para o cliente ... (RN08). | O veículo já existe; procurá-lo pelo cliente indicado. |
| Registre a execução (serviços e peças usados) antes de concluir. | Usar Registrar execução e depois Concluir serviço. |
| Entrega bloqueada: pagamento não registrado (RN07). | Registrar o pagamento do valor total antes da entrega. |
| A OS ... está ...; a operação exige ... | A OS está em outra etapa; conferir o status no alto da janela. |
| Operação permitida apenas para: ... | A função pertence a outro perfil. |

## 9. Apresente os resultados do desenvolvimento do sistema por meio do cronograma de execução (marcos de entrega)

Os nove marcos foram concluídos em cinco semanas, de forma iterativa e incremental, como previsto nas premissas (item 1c\*). Cada marco entregou um grupo de requisitos funcionando e testado.

**Quadro 8 - Cronograma de execução e marcos de entrega.**

| Marco | Entrega | Requisitos e testes | Período | Situação |
| --- | --- | --- | --- | --- |
| M1 | Banco de dados: 14 tabelas e dados iniciais | Quadro 29\*, RNF06 | Semana 1 | Concluído |
| M2 | Acesso e cadastros: login, usuários, clientes, veículos, catálogos e fornecedores | RF01 a RF07 | Semana 1 | Concluído |
| M3 | Ordem de serviço: abertura, classificação, diagnóstico, status e histórico | RF08 a RF13 | Semana 2 | Concluído |
| M4 | Orçamento: geração, versões, aprovação, PDF e decisão do cliente | RF14 a RF20 | Semana 2 | Concluído |
| M5 | Peças e compras, execução e conclusão | RF21 a RF28 | Semana 3 | Concluído |
| M6 | Aviso ao cliente, pagamento, entrega, histórico, relatórios e painel | RF29 a RF35 | Semana 3 | Concluído |
| M7 | Testes automatizados, backup, manuais e publicação no GitHub | RNF02 a RNF10; item 10 | Semana 4 | Concluído |
| M8 | Servidor central e estações na rede local: HTTP/JSON, sessões e só endereços privados | RNF03, RNF15; CT-I05 a CT-I07, CT-N06 a CT-N10 | Semana 5 | Concluído |
| M9 | Compras sem OS: pedido pelo atendente e pelo mecânico, para repor o estoque, e filtros das solicitações | RF22, RF23; CT-U26 a CT-U30, CT-I08 | Semana 5 | Concluído |

**Quadro 9 - Rastreabilidade entre requisitos funcionais e métodos dos controladores.**

| Requisitos | Controlador | Métodos |
| --- | --- | --- |
| RF01, RF02 | AuthController | autenticar, salvar\_usuario, alternar\_ativo |
| RF03 a RF07 | CadastroController | salvar\_cliente, salvar\_veiculo, salvar\_servico, salvar\_peca, salvar\_fornecedor e as consultas get\_... (com pesquisa por descrição ou código) |
| RF08 a RF13 | OSController | abrir\_os, pendencias (RF10), classificar, registrar\_diagnostico, adicionar\_itens, remover\_item, get\_historico\_status (RF12, com a função mudar\_status), get\_lista |
| RF14 a RF20 | OrcamentoController | gerar\_orcamento (chamado por OSController.enviar\_orcamento), alterar\_valor\_item, aprovar, exportar\_pdf, registrar\_decisao\_cliente (com OSController.autorizar\_execucao no RF19) |
| RF21 a RF25 | PecasComprasController | verificar\_pecas, solicitar\_faltantes, solicitar\_compra (com ou sem OS), alterar\_solicitacao, get\_solicitacoes (filtros), resumo\_solicitacoes, registrar\_compra, registrar\_recebimento, cancelar\_solicitacao, registrar\_destinacao (a baixa do RF24 é feita por ServicoEstoque) |
| RF26 a RF29 | OSController | registrar\_execucao, concluir\_servico, pendencias (RF28), gerar\_mensagem, registrar\_aviso\_cliente |
| RF30 a RF32 | PagamentoController | registrar\_pagamento, entregar\_veiculo |
| RF33 a RF35 | RelatorioController | historico\_manutencao, gerar, exportar\_pdf, painel |

### a. Interfaces com o usuário

As figuras mostram as principais telas, capturadas com uma base de demonstração que tem quatro OS em etapas diferentes. Os campos de data têm calendário e atalhos de período. A interface usa rótulos em todos os campos, fonte ampliada e navegação por teclado (RNF01, RNF13).

**Figura 1 - Tela de login da estação, com o endereço do servidor central (RF01).**

![Tela de login](telas/01_login.png)

**Figura 2 - Painel do gerente: OS por etapa, pendências e alerta de estoque mínimo (RF15, RF35).**

![Painel do gerente](telas/02_painel_gerente.png)

**Figura 3 - Painel do mecânico: OS novas e sob sua responsabilidade (RF10).**

![Painel do mecânico](telas/10_painel_mecanico.png)

**Figura 4 - Consulta de ordens de serviço com filtros (RF13).**

![Consulta de ordens de serviço](telas/03_ordens_servico.png)

**Figura 5 - Janela da OS aberta, com o botão de classificação do atendimento (RF09).**

![Janela da OS aberta](telas/11_os_aberta_mecanico.png)

**Figura 6 - Janela da OS em diagnóstico: o mecânico revisa os itens e envia o orçamento ao gerente (RF11, RF14).**

![OS em diagnóstico](telas/13_os_orcamento_preparacao.png)

**Figura 7 - Janela da OS aguardando o gerente: alterar valor e aprovar o orçamento (RF16).**

![OS aguardando o gerente](telas/09_os_aprovacao_gerente.png)

**Figura 8 - Janela de uma OS encerrada, vista pelo atendente (RF30 a RF32).**

![OS encerrada](telas/12_os_encerrada.png)

**Figura 9 - Cadastro de clientes e veículos e acesso ao histórico (RF03, RF04, RF33).**

![Clientes e veículos](telas/04_clientes_veiculos.png)

**Figura 10 - Solicitações de compra de peças (RF22, RF23).**

![Compras](telas/05_compras.png)

**Figura 11 - Catálogo de serviços, peças e fornecedores (RF05 a RF07).**

![Catálogo](telas/06_catalogo.png)

**Figura 12 - Pesquisa de peças e serviços, para o atendente e o mecânico (RF05, RF06).**

![Peças e serviços](telas/14_pecas_servicos.png)

**Figura 13 - Cadastro de usuários e perfis (RF02).**

![Usuários](telas/07_usuarios.png)

**Figura 14 - Relatório gerencial (RF34).**

![Relatório gerencial](telas/08_relatorios.png)

**Figura 15 - Painel do gerente no tema escuro (RF35).**

![Painel do gerente no tema escuro](telas/escuro/02_painel_gerente.png)

**Figura 16 - Diálogo de abertura de OS, com os campos validados (RF08).**

![Diálogo de abertura de OS](telas/15_dialogo_nova_os.png)

**Figura 17 - Pedido de compra de peça, para uma OS ou para repor o estoque (RF22).**

![Pedido de compra de peça](telas/16_dialogo_compra.png)

### b. Entregas no GitHub dos códigos

O código é versionado com Git e publicado no GitHub (RNF08), no repositório público [github.com/Gustavo-A-dos-Santos/oficinafacil](https://github.com/Gustavo-A-dos-Santos/oficinafacil), na ramificação main.

**Quadro 10 - Organização do repositório.**

| Caminho | Conteúdo |
| --- | --- |
| README.md | Descrição do sistema, como instalar, executar e testar. |
| servidor.py | Ponto de entrada do servidor central. |
| main.py | Ponto de entrada da estação de trabalho. |
| requirements.txt | Biblioteca da interface (PySide6-Essentials 6.11.3). O requirements-dev.txt acrescenta o pytest e o pytest-qt, usados só nos testes. |
| oficinafacil/ | Código-fonte, nos pacotes apresentacao, comunicacao, controle, servico, persistencia e modelo. |
| tests/ | Testes automatizados: apoio.py (pré-condições comuns), test\_unitarios.py, test\_compras.py, test\_integracao.py, test\_rede.py e test\_nao\_funcionais.py (unittest); interface/conftest.py e interface/test\_sistema.py (testes pela tela, pytest-qt). |
| docs/ | Documentação dos itens 8 a 10, design system, capturas das telas e docs/testes (como foi testado e resultado da última execução). |
| .gitignore | Exclui o banco local e os backups, que contêm dados de clientes (RNF04). |

**Quadro 11 - Entregas no GitHub.**

| Entrega | Conteúdo | Itens |
| --- | --- | --- |
| Commit aa4e6be (10/11/2026) | Servidor central e estações na rede local, interface em PySide6 com temas claro e escuro, compras sem OS com filtros e testes CT-U26 a CT-U30, CT-I05 a CT-I08 e CT-N06 a CT-N09. | 8, 9 e 10 |
| Commit 5770c85 (07/11/2026) | Envio do orçamento pelo mecânico, pesquisa de peças e serviços, campos de data com calendário, novo layout do PDF e testes CT-U22 a CT-U25. | 9 e 10 |
| Commit 978c2c7 (07/11/2026) | Documentação: endereço do repositório no item 9b. | 9 |
| Commit bc9af7e (07/11/2026) | Sistema completo: código-fonte, testes automatizados, README, documentação e capturas de tela. | 8, 9 e 10 |

Para enviar uma alteração, na pasta sistema: git add .; git commit -m "descrição"; git push. Para obter o código: git clone https://github.com/Gustavo-A-dos-Santos/oficinafacil.git.

# Terceira Parte

## 10. Testes do sistema quanto aos objetivos e ao ciclo de vida do sistema

O OficinaFácil é testado em três camadas automáticas e uma manual. O unittest cobre as regras, a integração e a rede (49 testes). O pytest-qt testa as telas (10 testes), no papel que o Selenium tem num sistema web. Os 59 foram aprovados em 07/12/2026. A aceitação é manual, com os três perfis. Os testes verificam os objetivos da Primeira Parte (requisitos funcionais, regras de negócio e requisitos não funcionais) e acompanham o ciclo de vida, da construção à manutenção. Seguem a divisão de Sommerville (2011) entre testes de desenvolvimento, de sistema e de aceitação.

**Por que não o Selenium.** O Selenium controla navegadores e só testa páginas web. As estações do OficinaFácil são um programa de desktop em PySide6 (Qt), e o servidor só troca JSON, então não há página para o Selenium abrir. O pytest-qt faz o mesmo trabalho nas janelas Qt, como mostra o Quadro 12.

**Quadro 12 - Equivalência entre o Selenium e o pytest-qt.**

| Ação no teste | Selenium (sistema web) | pytest-qt (OficinaFácil) |
| --- | --- | --- |
| Abrir a aplicação | Abre o navegador na página | Cria a janela da estação (App) |
| Achar um campo | find\_element(...) | Atributo da tela, por exemplo tela.login |
| Digitar | send\_keys("gerente") | digitar(qtbot, tela.login, "gerente"), tecla por tecla, com acentos |
| Clicar | click() | qtbot.mouseClick(botao, Qt.LeftButton) |
| Esperar a resposta | WebDriverWait(...) | qtbot.waitUntil(...) |
| Conferir o resultado | Texto da página | Texto do rótulo, status da OS, linhas da tabela |
| Rodar sem tela | Navegador headless | QT\_QPA\_PLATFORM=offscreen |

### a. Seminário sobre os testes de software (apresentação de seminário do sorteio sobre testes e com conteúdo gamificado)

&#91;Preencher com o tema de teste sorteado, o resumo do conteúdo apresentado e a dinâmica gamificada usada na apresentação.\]

### b. Escolha do tipo de teste com base nos seminários

Foram escolhidos seis tipos de teste (Quadro 13). Os cinco primeiros são automatizados e rodam a cada alteração do código; a aceitação é manual.

**Quadro 13 - Tipos de teste escolhidos.**

| Tipo | Objetivo no OficinaFácil | Forma |
| --- | --- | --- |
| Unitário | Verificar cada regra isolada: hash de senha, placa única, cálculo do orçamento, versões, transições de status inválidas, solicitações de compra com e sem OS. | Automatizado, unittest (test\_unitarios.py e test\_compras.py) |
| Integração | Verificar controladores, serviços, DAOs e banco juntos, percorrendo o ciclo completo da OS do diagrama de estados (Figura 13\*). | Automatizado, unittest (test\_integracao.py) |
| Integração cliente-servidor | Verificar estação e servidor juntos, pela rede: login remoto, duas estações na mesma OS, regra violada chegando à estação e PDF gerado no servidor. | Automatizado, unittest (test\_rede.py) |
| Não funcional | Verificar segurança (SQL Injection, sessão obrigatória, perfil conferido no servidor, passos internos bloqueados), só endereços privados, servidor fora do ar, transações, rastreabilidade, backup e desempenho com 10.000 OS. | Automatizado, unittest (test\_nao\_funcionais.py e test\_rede.py) |
| Sistema (interface, caixa-preta) | Usar as telas como o funcionário usaria: digitar, clicar e conferir o que aparece, seguindo o manual de usuário. | Automatizado, pytest-qt (tests/interface/test\_sistema.py) |
| Aceitação | Os três perfis usam o sistema numa sessão guiada, com a base de demonstração, e confirmam que ele atende ao processo TO-BE. | Manual |

#### Requisitos do projeto

As regras de negócio RN01 a RN10 definem o fluxo da OS. Uma falha nelas, como entregar o veículo sem pagamento ou executar o serviço sem aprovação, quebra o processo TO-BE. Por isso cada regra tem testes unitários e o fluxo inteiro tem testes de integração. Os requisitos não funcionais mensuráveis (RNF02, RNF03, RNF05, RNF06, RNF09, RNF10 e RNF15) têm testes próprios. Como várias estações usam o mesmo servidor, a comunicação é testada de ponta a ponta, e as telas, pelo pytest-qt.

#### Risco associado e impacto no usuário final

**Quadro 14 - Riscos, impacto no usuário final e testes que os mitigam.**

| Risco | Impacto | Casos de teste |
| --- | --- | --- |
| Veículo entregue sem pagamento | Prejuízo financeiro direto para a oficina. | CT-U12, CT-I01, CT-I02, CT-S03 |
| Cálculo errado do orçamento | Cobrança errada e perda da confiança do cliente. | CT-U10, CT-U11 |
| Serviço executado sem aprovação | Conflito com o cliente (RN03). | CT-U12, CT-U31, CT-I03 |
| Estoque inconsistente | Falta de peça e atraso no serviço. | CT-U14, CT-I01, CT-I02 |
| Vazamento ou perda de dados | Descumprimento da LGPD e perda do histórico. | CT-U01, CT-N02, CT-N04 |
| Lentidão com muitas OS | Atendimento demorado no balcão. | CT-N05 |
| Servidor desligado ou estação fora da rede | Balcão parado até a rede voltar. | CT-N09 |
| Acesso de fora da oficina, perfil forjado ou chamada direta a passos internos | Dados de clientes expostos (LGPD) e fluxo da OS burlado. | CT-N06, CT-N07, CT-N08, CT-N10 |
| Tela que não reflete a regra (botão errado para o perfil, aviso que não aparece) | Funcionário confuso ou operação feita pelo perfil errado. | CT-S01, CT-S03 |

#### Recursos disponíveis (tempo e equipe)

O projeto tem um desenvolvedor e poucas semanas para os testes. Por isso as ferramentas são gratuitas e leves: o unittest já vem com o Python e roda os 49 testes em cerca de 20 segundos; o pytest e o pytest-qt são instalados com um único comando e rodam os 59 testes, inclusive as telas, sem abrir janela, em cerca de 73 segundos (30 deles no CT-S09, que espera a atualização automática do painel).

### c. Materiais usados no teste (ferramentas) - Função de cada ferramenta e como ela será utilizada durante os testes

**Quadro 15 - Ferramentas de teste.**

| Categoria | Ferramenta | Função e forma de uso |
| --- | --- | --- |
| Teste automatizado (regras, integração e rede) | unittest (biblioteca padrão do Python, equivalente ao JUnit) | Executa os testes unitários, de integração e não funcionais. Cada teste usa um banco novo em memória, então os testes são independentes e não alteram o banco real; os testes de rede sobem um servidor de verdade em 127.0.0.1, numa porta livre. |
| Teste automatizado de interface | pytest-qt (com o QtTest, do próprio Qt), no papel do Selenium | Abre a estação ligada a um servidor de teste, digita nos campos, clica nos botões e confere textos, status e tabelas. Roda sem janela com QT\_QPA\_PLATFORM=offscreen. |
| Execução dos testes | pytest | Um só comando, python -m pytest, roda os testes do unittest e os do pytest-qt e mostra o relatório. No PyCharm, pela configuração Todos os testes (pytest). |
| Gestão de testes | GitHub Issues e GitHub Projects (no lugar de TestRail ou JIRA) | Cada defeito vira uma issue com o código do caso de teste; o quadro do Project acompanha as colunas A fazer, Em correção, Retestar e Fechado. |
| Desempenho | time.perf\_counter, dentro do unittest (no lugar do JMeter) | O caso CT-N05 insere 10.000 OS e mede o tempo das consultas principais. O servidor atende só a rede da oficina, com poucas estações, então a carga do JMeter não se justifica. |
| Versionamento | Git e GitHub | Os testes ficam na pasta tests, junto com o código, e mudam no mesmo commit da funcionalidade testada. |

### d. Script detalhado e escrita do tipo de teste que será realizado (como os scripts serão documentados e versionados)

Cada teste automatizado é uma função ou um método chamado test\_CT\_\<tipo>\<número>\_\<descrição>, com uma docstring que explica o objetivo e o requisito verificado. O código do caso (CT-U unitário, CT-I integração, CT-N não funcional, CT-S sistema) liga o teste à listagem do item 10e. Os testes são versionados no Git junto com o código.

#### Estrutura dos scripts (cabeçalho, pré-condições, passos, resultados esperados)

**Quadro 16 - Estrutura dos testes automatizados.**

| Parte | unittest (CT-U, CT-I, CT-N) | pytest-qt (CT-S) |
| --- | --- | --- |
| Cabeçalho | Nome do método (código do caso) e docstring com objetivo e requisito. | Nome da função (código do caso) e docstring com objetivo e requisito. |
| Pré-condições | setUp() da classe BaseTeste (tests/apoio.py): banco novo em memória, com os três usuários e o catálogo inicial, e os sete controladores; nos testes de rede, a classe BaseRede também sobe o servidor central. | Fixtures servidor e estacao (tests/interface/conftest.py): servidor de teste com banco novo em memória e a estação na tela de login. Quando o roteiro começa numa etapa adiantada, a classe Cenario monta a OS direto no servidor. |
| Passos | Chamadas aos métodos dos controladores, na ordem do caso de uso. | Digitação e cliques nas telas, na ordem do roteiro. O robô agenda a resposta das janelas de diálogo antes do clique (ao\_abrir\_dialogo); um vigia fecha o diálogo que fique 10 s sem resposta e reprova o teste. |
| Resultados esperados | assertEqual, assertIn, assertRaises etc. | assert sobre o texto dos rótulos, a tela aberta e o status da OS. |

#### Exemplos de scripts para cada tipo de teste escolhido

**Quadro 17 - Caso de teste unitário CT-U11.**

| Campo | Conteúdo |
| --- | --- |
| Caso | CT-U11: alteração de valor gera nova versão do orçamento |
| Requisitos | RF16, RN10 |
| Pré-condição | OS com diagnóstico registrado: 1 serviço de R$ 250,00 e 2 peças de R$ 265,00. |
| Passos | O gerente altera o valor do serviço para R$ 200,00. |
| Resultado esperado | Versão 1 ALTERADO; versão 2 PENDENTE\_APROVACAO com total de R$ 730,00; a OS continua Aguardando gerente. |

Código do teste (tests/test\_unitarios.py):

```python
def test_CT_U11_alteracao_gera_nova_versao(self):
    """RF16, RN10."""
    os_id = self.os_aguardando_gerente()
    item = self.c.os.get_itens(os_id)[0][0]
    self.c.orcamento.alterar_valor_item(self.gerente, os_id, "servico", item.id, 200)
    versoes = self.c.orcamento.get_versoes(os_id)
    self.assertEqual([v.situacao for v in versoes], [SituacaoOrcamento.ALTERADO, SituacaoOrcamento.PENDENTE_APROVACAO])
    self.assertEqual(versoes[1].valor_total, 730.0)
    self.assertEqual(self.status(os_id), StatusOS.AGUARDANDO_GERENTE)
```

**Quadro 18 - Caso de teste de integração CT-I03.**

| Campo | Conteúdo |
| --- | --- |
| Caso | CT-I03: rejeição do orçamento cancela a OS |
| Requisitos | RF18, RF20, RN09 |
| Pré-condição | Cliente e veículo cadastrados; pastilha de freio com 4 unidades em estoque. |
| Passos | Abrir a OS; classificar como avaliação completa; registrar o diagnóstico e enviar o orçamento; o gerente aprova; o atendente registra a rejeição com o motivo “Achou caro”. |
| Resultado esperado | OS Cancelada com o motivo gravado; orçamento REJEITADO; estoque inalterado. |

Código do teste (tests/test\_integracao.py):

```python
def test_CT_I03_rejeicao_cancela_a_os(self):
    """RF18, RF20, RN09: cancelada com motivo, sem mexer no estoque."""
    c = self.c
    os_id = c.os.abrir_os(self.atendente, 1, 1, "Freio rangendo", 150000)
    c.os.classificar(self.atendente, os_id, False, self.mecanico.id)
    c.os.registrar_diagnostico(self.mecanico, os_id, "Pastilhas gastas", [(3, 1)], [(4, 1)])
    c.os.enviar_orcamento(self.mecanico, os_id)
    c.orcamento.aprovar(self.gerente, os_id)
    c.orcamento.registrar_decisao_cliente(self.atendente, os_id, False, "Achou caro")
    os_ = c.os.get_os(os_id)
    self.assertEqual((os_.status, os_.motivo_cancelamento), (S.CANCELADA, "Achou caro"))
    self.assertEqual(c.orcamento.get_atual(os_id).situacao, SituacaoOrcamento.REJEITADO)
    self.assertEqual(self.estoque(4), 4)
```

**Quadro 19 - Caso de teste não funcional CT-N02.**

| Campo | Conteúdo |
| --- | --- |
| Caso | CT-N02: resistência a SQL Injection |
| Requisito | RNF03 |
| Pré-condição | Banco com os dados iniciais. |
| Passos | Tentar o login com o texto ' OR '1'='1; buscar cliente com o texto '; DROP TABLE cliente; -- |
| Resultado esperado | Login recusado; busca sem resultado; tabela cliente intacta. |

Código do teste (tests/test\_nao\_funcionais.py):

```python
def test_CT_N02_sql_injection(self):
    """RNF03: entradas maliciosas são tratadas como texto (consultas parametrizadas)."""
    self.assertIsNone(self.c.auth.autenticar("' OR '1'='1", "' OR '1'='1"))
    self.assertEqual(self.c.cadastro.get_clientes("'; DROP TABLE cliente; --"), [])
    self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM cliente").fetchone()[0], 1)
```

**Quadro 20 - Caso de teste de integração cliente-servidor CT-I05.**

| Campo | Conteúdo |
| --- | --- |
| Caso | CT-I05: a OS aberta numa estação aparece em outra |
| Requisitos | RF01, RF08, RF10, RNF15 |
| Pré-condição | Servidor central no ar com banco novo; duas estações autenticadas (atendente e mecânico). |
| Passos | A estação do balcão abre a OS; a estação da oficina consulta as pendências do mecânico. |
| Resultado esperado | A OS aparece nas pendências da outra estação, com o status Aberta. |

Código do teste (tests/test\_rede.py):

```python
def test_CT_I05_duas_estacoes_na_mesma_os(self):
    """RF01, RF08, RF10: a OS aberta numa estação aparece nas pendências do mecânico em outra estação."""
    balcao, atendente = self.estacao("atendente")
    oficina, mecanico = self.estacao("mecanico")
    os_id = balcao.os.abrir_os(atendente, 1, 1, "Barulho no motor", 150000)
    self.assertIn(os_id, [o.id for o in oficina.os.pendencias(mecanico)])
    self.assertEqual(oficina.os.get_os(os_id).status, S.ABERTA)
```

**Quadro 21 - Caso de teste de sistema CT-S01 (interface, pytest-qt).**

| Campo | Conteúdo |
| --- | --- |
| Caso | CT-S01: login e páginas de cada perfil |
| Requisitos | RF01, RNF03 |
| Pré-condição | Servidor de teste com banco novo; estação aberta na tela de login. |
| Passos | 1. Digitar o login atendente e uma senha errada e clicar em Entrar. 2. Entrar com cada perfil (atendente, mecânico, gerente), saindo pelo botão Sair entre um e outro. |
| Resultado esperado | No passo 1, o aviso “Login ou senha inválidos, ou usuário inativo.” e ninguém entra; no passo 2, o menu de cada perfil igual ao Quadro 6. |
| Resultado obtido (07/12/2026) | Aprovado. |

Código do teste (tests/interface/test\_sistema.py):

```python
def test_CT_S01_login_e_paginas_por_perfil(qtbot, estacao):
    """RF01, RNF03: senha errada mostra o aviso e não entra; cada perfil vê só as páginas do Quadro 6."""
    tela = estacao.tela
    digitar(qtbot, tela.login, "atendente")
    digitar(qtbot, tela.senha, "errada")
    qtbot.mouseClick(tela.entrar_btn, Qt.LeftButton)
    assert tela.aviso.text() == "Login ou senha inválidos, ou usuário inativo."
    assert estacao.usuario is None

    esperado = {
        "atendente": ["Painel", "Ordens de serviço", "Clientes e veículos", "Peças e serviços", "Compras"],
        "mecanico": ["Painel", "Ordens de serviço", "Peças e serviços", "Compras"],
        "gerente": ["Painel", "Ordens de serviço", "Clientes e veículos", "Compras", "Catálogo", "Usuários",
                    "Relatórios"],
    }
    for login, paginas in esperado.items():
        assert menu(entrar(qtbot, estacao, login)) == paginas
```

### e. Planejamento de todos os casos de teste que serão realizados no sistema (cronograma para a execução dos testes e marcos importantes do ciclo de vida do sistema)

**Quadro 22 - Cronograma dos testes e marcos do ciclo de vida.**

| Fase do ciclo de vida | Testes | Quando |
| --- | --- | --- |
| Construção (marcos M1 a M6) | Unitários de cada módulo, escritos junto com a função. | A cada funcionalidade concluída |
| Integração (fim do M6) | CT-I01 a CT-I04 | Ao fechar o fluxo completo da OS |
| Verificação dos RNF (M7) | CT-N01 a CT-N05 | Antes da publicação no GitHub |
| Cliente-servidor (M8) | CT-I05 a CT-I07 e CT-N06 a CT-N10 | Ao ligar as estações ao servidor central |
| Compras sem OS (M9) | CT-U26 a CT-U30 e CT-I08 | Ao liberar o pedido de compra para todos os perfis |
| Sistema (interface) | CT-S01 a CT-S10, com o pytest-qt; correção do defeito do duplo clique e reteste | Executados em 07/12/2026 |
| Validação e aceitação | Sessão guiada com os três perfis, na base de demonstração | Antes da entrega da Terceira Parte |
| Manutenção | Bateria automática completa (regressão), com python -m pytest | Antes de cada novo commit |

#### Listagem de todos os casos de teste, organizados por tipo e prioridade, com o critério de sucesso

O Quadro 23 lista os 59 casos de teste, todos automatizados e aprovados: 49 no unittest e 10 de sistema no pytest-qt. Dentro de cada tipo, os casos estão em ordem de prioridade.

**Quadro 23 - Casos de teste por tipo e prioridade, com o critério de sucesso.**

| Código | Tipo | Descrição | Requisitos | Prioridade | Critério de sucesso |
| --- | --- | --- | --- | --- | --- |
| CT-U01 | Unitário | Hash não guarda a senha em texto e confere corretamente | RNF03 | Alta | Senha ausente do hash; conferência certa e errada |
| CT-U02 | Unitário | Login válido e inválido | RF01 | Alta | Usuário retornado só com login e senha corretos |
| CT-U04 | Unitário | Perfil sem permissão é barrado | RNF03 | Alta | Erro de regra de negócio |
| CT-U05 | Unitário | Placa única, inclusive com hífen ou minúscula | RN08 | Alta | Segundo cadastro recusado |
| CT-U08 | Unitário | Veículo deve pertencer ao cliente da OS | RN08 | Alta | Abertura recusada |
| CT-U09 | Unitário | OS nasce Aberta, com histórico | RF08, RF12 | Alta | Status e histórico com o atendente |
| CT-U10 | Unitário | Cálculo do orçamento | RF14 | Alta | Total de R$ 780,00 |
| CT-U11 | Unitário | Alteração de valor cria nova versão | RF16, RN10 | Alta | Versões e total corretos |
| CT-U12 | Unitário | Transição de status inválida | RN02, RN03 | Alta | Erro e status inalterado |
| CT-U14 | Unitário | Verificação de peças em falta | RF21 | Alta | Só a peça sem estoque, com a quantidade que falta |
| CT-U16 | Unitário | Gerente também abre OS; mecânico não | RF08 | Alta | OS aberta pelo gerente; mecânico recusado |
| CT-U19 | Unitário | Concluir exige a execução registrada | RF26, RF27 | Alta | Conclusão recusada sem a execução |
| CT-U20 | Unitário | Item fora do orçamento aprovado é recusado | RN10 | Alta | Execução com item a mais recusada |
| CT-U22 | Unitário | Orçamento só vai ao gerente após o envio do mecânico | RF11, RF14 | Alta | OS em diagnóstico até o envio; depois Aguardando gerente com total de R$ 780,00 |
| CT-U26 | Unitário | Compra para o estoque, sem OS, pedida pelo atendente e pelo mecânico | RF22, RF23 | Alta | Solicitação sem OS com quem pediu; estoque somado no recebimento |
| CT-U31 | Unitário | Passos internos fora da etapa certa (autorizar execução, gerar orçamento) | RF14, RF19 | Alta | As duas operações recusadas; status inalterado |
| CT-U03 | Unitário | Usuário inativo não entra | RF02 | Média | Autenticação recusada |
| CT-U06 | Unitário | Campos obrigatórios; CPF opcional | RF03, RNF04 | Média | Sem nome recusa; sem CPF grava nulo |
| CT-U07 | Unitário | Valor negativo recusado | RNF06 | Média | Erro de validação |
| CT-U13 | Unitário | Rejeição exige motivo | RF20, RN09 | Média | Erro sem motivo |
| CT-U15 | Unitário | PDF do orçamento | RF17, RN02 | Média | Recusado antes da aprovação; PDF válido depois |
| CT-U17 | Unitário | CPF repetido mostra o cliente existente | RF03 | Média | Cadastro recusado, com o nome do cliente |
| CT-U18 | Unitário | Serviço com valor base zero | RF05 | Média | Cadastro recusado |
| CT-U21 | Unitário | Cancelar solicitação de compra | RF23 | Média | Solicitação na situação Cancelada |
| CT-U23 | Unitário | Remover item e recusar envio sem serviço | RF11, RF14 | Média | Envio recusado; OS em diagnóstico |
| CT-U24 | Unitário | Pesquisa de peças e serviços sem acento e por código | RF05, RF06 | Média | Itens certos encontrados |
| CT-U25 | Unitário | Período do relatório validado e impresso no PDF | RF34 | Média | Período inválido recusado; PDF com o período |
| CT-U27 | Unitário | Filtros das solicitações de compra | RF23 | Média | Cada filtro devolve só as solicitações certas; OS inválida recusada |
| CT-U28 | Unitário | Quem pediu altera e cancela a solicitação pendente | RF22, RNF03 | Média | Outro perfil recusado; quantidade alterada e solicitação cancelada |
| CT-U29 | Unitário | Pedido repetido e pedido para OS encerrada | RF22 | Média | Os dois pedidos recusados |
| CT-U30 | Unitário | Banco antigo atualizado sem perder solicitações | RNF06 | Média | OS opcional e colunas novas; dados mantidos |
| CT-I01 | Integração | Ciclo completo com falta de peça (marcos t0 a t9) | RF08 a RF32 | Alta | Sequência de status e dados finais corretos |
| CT-I02 | Integração | Serviço simples sem orçamento e pagamento parcial | RF09, RF26, RF30 a RF32, RN01, RN07 | Alta | Sem orçamento; entrega só com o pagamento total |
| CT-I03 | Integração | Rejeição cancela a OS | RF18, RF20, RN09 | Alta | Cancelada com motivo; estoque intacto |
| CT-I05 | Integração | Duas estações na mesma OS, pelo servidor | RF01, RF08, RF10, RNF15 | Alta | OS aberta numa estação aparece na outra |
| CT-I06 | Integração | Ciclo remoto completo; entrega sem pagamento volta como erro | RF09 a RF32, RN07 | Alta | Erro RN07 na estação; OS Encerrada depois do pagamento |
| CT-I08 | Integração | Compra sem OS pela rede: pedido numa estação, filtro e recebimento em outra | RF22, RF23, RNF15 | Alta | Solicitação encontrada pelo filtro; recebimento registrado |
| CT-I04 | Integração | Consultas, histórico, painel e relatório | RF13, RF33 a RF35 | Média | Contagens e faturamento corretos |
| CT-I07 | Integração | PDF do orçamento gerado no servidor e salvo na estação | RF17 | Média | Arquivo PDF válido na estação |
| CT-N01 | Não funcional | Transação desfeita em caso de erro | RNF06 | Alta | Nenhum registro parcial |
| CT-N02 | Não funcional | SQL Injection | RNF03 | Alta | Ataque sem efeito |
| CT-N06 | Não funcional | Chamada sem sessão é recusada | RNF03 | Alta | Login errado não abre sessão; chamada recusada |
| CT-N07 | Não funcional | Só endereços privados da rede local | RNF15 | Alta | Endereço público recusado no servidor e na estação |
| CT-N08 | Não funcional | Perfil conferido no servidor; hash da senha não sai dele | RNF03 | Alta | Perfil forjado recusado; usuário sem hash |
| CT-N10 | Não funcional | Estação não chama sozinha os passos internos de outras operações | RNF03 | Alta | Chamada direta recusada pelo servidor |
| CT-N03 | Não funcional | Rastreabilidade das mudanças de status | RNF09 | Média | Usuário, data e hora em cada mudança |
| CT-N04 | Não funcional | Backup diário | RNF05 | Média | Arquivo criado e legível |
| CT-N05 | Não funcional | Desempenho com 10.000 OS | RNF02, RNF10 | Média | Cada consulta em menos de 3 segundos |
| CT-N09 | Não funcional | Servidor fora do ar | RNF05 | Média | Aviso “Sem conexão com o servidor” |
| CT-S01 | Sistema (pytest-qt) | Login pela tela: cada perfil vê só as suas páginas | RF01, RNF03 | Alta | Aviso com senha errada; páginas conforme o Quadro 6 |
| CT-S02 | Sistema (pytest-qt) | Atendimento completo pela interface, do cadastro à entrega | RF03 a RF32 | Alta | OS Encerrada, sem erro de tela |
| CT-S03 | Sistema (pytest-qt) | Entrega sem pagamento bloqueada | RF31, RN07 | Alta | Aviso exibido; status inalterado |
| CT-S04 | Sistema (pytest-qt) | Exportar o orçamento em PDF | RF17 | Média | Arquivo PDF criado com os itens e o total |
| CT-S06 | Sistema (pytest-qt) | Filtros da consulta de OS | RF13 | Média | Lista coerente com os filtros |
| CT-S07 | Sistema (pytest-qt) | Abrir OS e registrar diagnóstico em até 3 telas | RNF01 | Média | No máximo 3 janelas |
| CT-S09 | Sistema (pytest-qt) | Duas estações abertas ao mesmo tempo | RNF15 | Média | OS aberta numa estação aparece no painel da outra em até 30 segundos |
| CT-S10 | Sistema (pytest-qt) | Atendente pede peça para o estoque; gerente compra e recebe | RF22, RF23 | Média | Pedido aparece em Compras; estoque atualizado no recebimento |
| CT-S05 | Sistema (pytest-qt) | Avisar cliente: mensagem copiada e aviso registrado | RF29 | Baixa | Texto na área de transferência; data do aviso na OS |
| CT-S08 | Sistema (pytest-qt) | Navegação por teclado (Tab e Enter no login) | RNF13 | Baixa | Login feito sem mouse |

**Critério geral de aceitação:** todos os casos de prioridade Alta aprovados e nenhum defeito de prioridade Alta em aberto. Defeitos dos casos de prioridade Média e Baixa ficam registrados como issue no GitHub.

**Resultado da execução.** Em 07/12/2026, o comando python -m pytest -v executou os 59 testes automatizados, e todos foram aprovados, no Python 3.14.4 sob o Linux (Pop!\_OS 26.04), em 73 segundos. A saída completa e o arquivo JUnit estão em docs/testes, no repositório.

**Quadro 24 - Resultado por tipo de teste.**

| Tipo | Casos | Ferramenta | Aprovados |
| --- | --- | --- | --- |
| Unitário | CT-U01 a CT-U31 | unittest | 31 de 31 |
| Integração | CT-I01 a CT-I04 | unittest | 4 de 4 |
| Integração cliente-servidor | CT-I05 a CT-I08 | unittest | 4 de 4 |
| Não funcional | CT-N01 a CT-N10 | unittest | 10 de 10 |
| Sistema (interface) | CT-S01 a CT-S10 | pytest-qt | 10 de 10 |
| Total | 59 casos |  | 59 de 59 |

**Quadro 25 - Defeito encontrado pelos testes de interface.**

| Caso | Defeito | Correção | Reteste |
| --- | --- | --- | --- |
| CT-S10 | O duplo clique numa linha de tabela executava a ação duas vezes, porque os sinais doubleClicked e activated do Qt estavam ligados à mesma ação. Em Peças e serviços, o pedido de compra abria duas vezes seguidas; em Compras, a alteração da quantidade também. | Classe Tabela (oficinafacil/apresentacao/componentes.py): só o sinal activated, que já cobre o duplo clique e o Enter. | CT-S10 aprovado; bateria completa aprovada (59 de 59). |

A aceitação com os três perfis, numa sessão guiada com a base de demonstração, ainda será feita antes da entrega da Terceira Parte.

## 11. Considerações finais (conclusões e trabalhos futuros)

O OficinaFácil cumpre o que a Primeira Parte modelou. Os 35 requisitos funcionais e as 10 regras de negócio estão implementados, e os 59 testes automatizados foram aprovados, inclusive os 10 que usam as telas como o funcionário. O processo TO-BE passou a ter um registro único da OS, da abertura à entrega. Cada etapa fica com o seu perfil, e o sistema bloqueia as falhas mais caras do processo antigo: serviço sem aprovação, peça sem controle de estoque e entrega sem pagamento.

A arquitetura cliente-servidor na rede local atende a uma oficina pequena sem custo de licença nem de hospedagem. Ela exige só Python nos computadores e um deles ligado durante o expediente, e os dados dos clientes não saem da oficina (LGPD).

**Trabalhos futuros:**

- rodar os 59 testes a cada envio ao GitHub, com o GitHub Actions;
- enviar o aviso ao cliente direto pelo WhatsApp, sem copiar e colar;
- cópia automática dos backups para a nuvem;
- acesso pelo celular para o mecânico registrar o diagnóstico junto ao veículo.

Questão em aberto: confirmar com a professora se os itens 11 e 12 fazem parte do escopo da entrega.
