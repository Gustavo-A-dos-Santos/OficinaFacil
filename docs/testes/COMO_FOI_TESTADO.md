# Como o OficinaFácil foi testado

Execução de 07/12/2026: **59 testes automatizados, 59 aprovados** (Pop!_OS 26.04 LTS, Python 3.14.4,
PySide6 6.11.3, pytest 9.2.0, pytest-qt 4.5.0). A saída completa está em [`resultado_pytest.txt`](resultado_pytest.txt)
e no formato JUnit em [`resultado_junit.xml`](resultado_junit.xml).

| Tipo | Casos | Ferramenta | Arquivo | Resultado |
|---|---|---|---|---|
| Unitário | CT-U01 a CT-U31 (31) | unittest | tests/test_unitarios.py, tests/test_compras.py | 31 aprovados |
| Integração | CT-I01 a CT-I04 (4) | unittest | tests/test_integracao.py | 4 aprovados |
| Integração cliente-servidor | CT-I05 a CT-I08 (4) | unittest | tests/test_rede.py | 4 aprovados |
| Não funcional | CT-N01 a CT-N10 (10) | unittest | tests/test_nao_funcionais.py, tests/test_rede.py | 10 aprovados |
| Sistema (interface) | CT-S01 a CT-S10 (10) | pytest-qt | tests/interface/test_sistema.py | 10 aprovados |

## Como executar

Na pasta `sistema`, uma vez só:

```
python -m pip install -r requirements-dev.txt
```

Depois:

```
python -m pytest -v                          # os 59 testes
python -m pytest tests/interface -v          # só os 10 de interface
python -m unittest discover -s tests -v      # só os 49 do unittest (não precisa do pytest)
```

No PyCharm: configurações **Todos os testes (pytest)**, **Testes de interface (pytest-qt)** e **Testes** (unittest).

## Testes de unidade, integração e não funcionais (unittest)

Cada teste cria um banco SQLite novo em memória com os dados iniciais (três usuários, catálogo, um cliente e um
veículo), chama os métodos dos controladores na ordem do caso de uso e confere o resultado com `assertEqual`,
`assertIn` e `assertRaises`. Os testes de rede (`test_rede.py`) sobem um servidor central de verdade em 127.0.0.1,
numa porta livre, e usam estações remotas (`ControladoresRemotos`) pela rede, como na oficina.

## Testes de sistema pela interface (pytest-qt)

O Selenium só controla navegadores, e as estações do OficinaFácil são um programa de desktop em PySide6 (Qt). O
pytest-qt faz o mesmo papel nas janelas Qt: um "robô" abre a estação, digita nos campos, clica nos botões e nas linhas
das tabelas, responde às janelas de diálogo e confere o que aparece na tela.

| Ação | Selenium (web) | pytest-qt (OficinaFácil) |
|---|---|---|
| Abrir a aplicação | abre o navegador | cria a estação (`App`) ligada ao servidor de teste |
| Digitar | `send_keys` | `digitar(qtbot, campo, texto)` (tecla por tecla, com acentos) |
| Clicar | `click()` | `qtbot.mouseClick` em botões, `clicar_linha` em tabelas |
| Esperar | `WebDriverWait` | `qtbot.waitUntil` (até 5 s) |
| Conferir | texto da página | aviso na tela, botões visíveis, status da OS, estoque, arquivo PDF |
| Sem tela | navegador headless | `QT_QPA_PLATFORM=offscreen` |

**Pré-condições** (`tests/interface/conftest.py`): cada teste sobe um servidor central em 127.0.0.1 com banco novo em
memória e abre uma ou mais estações na tela de login. Quando o roteiro começa numa etapa adiantada (por exemplo, "OS
concluída sem pagamento"), a OS é montada direto no servidor pela classe `Cenario`; só os passos do roteiro passam pela
interface. As telas rodam sem abrir janela no monitor, sem animações, e as preferências vão para uma pasta temporária.

**Janelas de diálogo:** como o diálogo trava a tela até ser respondido, o robô agenda a resposta antes do clique
(`ao_abrir_dialogo`). Um vigia fecha qualquer diálogo que fique 10 s sem resposta e reprova o teste, para a bateria
nunca travar.

**Única troca:** no CT-S04, a janela "Salvar como" é do sistema operacional; o teste informa o caminho do arquivo no
lugar do funcionário.

| Caso | O que o robô faz na tela | O que confere |
|---|---|---|
| CT-S01 | Tenta entrar com senha errada; depois entra com cada perfil | Aviso "Login ou senha inválidos, ou usuário inativo."; menu de cada perfil igual ao Quadro 6 |
| CT-S02 | Atendente cadastra cliente e veículo, abre e classifica a OS; mecânico diagnostica e envia; gerente aprova; atendente registra a aprovação do cliente; mecânico registra a execução e conclui; atendente avisa, recebe por PIX e entrega | Status a cada etapa, total de R$ 260,00, estoque baixado em 1, OS Encerrada |
| CT-S03 | Clica em Entregar veículo numa OS concluída sem pagamento | Aviso "Entrega bloqueada: pagamento não registrado (RN07)."; OS continua Concluída |
| CT-S04 | Exporta o orçamento aprovado em PDF | Arquivo PDF criado com os itens e o total de R$ 260,00 |
| CT-S05 | Clica em Avisar cliente e confirma | Mensagem com o nome do cliente e a placa na área de transferência; data do aviso gravada |
| CT-S06 | Filtra a consulta por status, depois por placa, e limpa os filtros | Só as OS certas em cada filtro; todas depois de limpar |
| CT-S07 | Abre a OS (atendente) e registra o diagnóstico (mecânico), contando as janelas | No máximo 3 janelas para cada funcionário |
| CT-S08 | Entra só pelo teclado: digita o login, Tab, senha, Enter | Cursor começa no login; Tab leva à senha; Enter entra |
| CT-S09 | Duas estações: o balcão abre a OS; ninguém mexe na oficina | A OS aparece sozinha no painel do mecânico em até 30 s |
| CT-S10 | Atendente pede a peça para o estoque com duplo clique em Peças e serviços; gerente registra a compra e o recebimento em Compras | Pedido sem OS, com a quantidade sugerida (2); estoque sobe 2 |

## Defeito encontrado e corrigido

| Caso | Defeito | Correção | Reteste |
|---|---|---|---|
| CT-S10 | O duplo clique numa linha de tabela executava a ação duas vezes, porque os sinais `doubleClicked` e `activated` do Qt estavam ligados à mesma ação. Em Peças e serviços, o pedido de compra abria duas vezes seguidas; em Compras, a alteração da quantidade também. | `oficinafacil/apresentacao/componentes.py`, classe `Tabela`: só o sinal `activated`, que já cobre o duplo clique e o Enter. | CT-S10 aprovado; bateria completa aprovada (59 de 59) |

Também foi corrigido um código de caso repetido: havia dois testes CT-U26. O teste dos passos internos fora da
etapa certa passou a ser o CT-U31.
