"""Testes de sistema pela interface (CT-S01 a CT-S10), com o pytest-qt: o robô usa as telas como o funcionário.

Executar, na pasta sistema:  python -m pytest tests/interface -v
Pré-condições comuns, ações do robô e cenários: tests/interface/conftest.py.
"""
import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from oficinafacil.apresentacao import componentes
from oficinafacil.modelo.atendimento import SituacaoCompra as SC, StatusOS as S

from conftest import (ESPERA, ao_abrir_dialogo, botoes, clicar, clicar_acao, clicar_dica, clicar_linha,
                      confirmar_dialogo, digitar, entrar, escolher, esperar_aviso, esperar_linhas, ir_para,
                      janela_da_os, menu)


def abrir_pela_lista(qtbot, tela, pagina, os_id):
    """Duplo clique na linha da OS (painel ou consulta) e devolve a janela da OS aberta."""
    clicar_linha(qtbot, pagina.tabela, os_id, duplo=True)
    return janela_da_os(qtbot, tela, os_id)


def painel(tela):
    return tela.paginas[0]


# ------------------------------------------------------------------ CT-S01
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


# ------------------------------------------------------------------ CT-S02
def test_CT_S02_atendimento_completo_pela_interface(qtbot, estacao, cenario):
    """RF03 a RF32: do cadastro do cliente à entrega do veículo, cada perfil na sua tela."""
    # atendente: cadastra cliente e veículo
    tela = entrar(qtbot, estacao, "atendente")
    pg = ir_para(qtbot, tela, "Clientes e veículos")
    for campo, valor in (("nome", "Maria Oliveira"), ("telefone", "(34) 99999-1234")):
        digitar(qtbot, pg.fc.campos[campo].controle, valor)
    clicar_dica(qtbot, pg, "Salvar o cliente")
    esperar_aviso(qtbot, estacao.janela, "Cliente salvo.")
    for campo, valor in (("placa", "QWE1A23"), ("marca", "Volkswagen"), ("modelo", "Gol"), ("ano", "2018"),
                         ("km", "50000")):
        digitar(qtbot, pg.fv.campos[campo].controle, valor)
    clicar_dica(qtbot, pg, "Salvar o veículo")
    esperar_aviso(qtbot, estacao.janela, "Veículo salvo.")

    # atendente: abre a OS e classifica como avaliação completa
    pg = ir_para(qtbot, tela, "Ordens de serviço")

    def nova_os(d):
        escolher(d.cliente, "Maria Oliveira")
        digitar(qtbot, d.problema, "Freio rangendo ao parar")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(nova_os)
    clicar_acao(qtbot, pg, "Nova OS")
    qtbot.waitUntil(lambda: bool(tela.janelas_os()), timeout=ESPERA)
    janela = tela.janelas_os()[0]
    os_id = janela.os_id
    assert cenario.status(os_id) == S.ABERTA

    def classificar(d):
        escolher(d.campos["tipo"].controle, "Avaliação completa")
        escolher(d.campos["m"].controle, "João Pereira")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(classificar)
    clicar(qtbot, janela, "Classificar atendimento")
    qtbot.waitUntil(lambda: cenario.status(os_id) == S.EM_DIAGNOSTICO, timeout=ESPERA)

    # mecânico: diagnostica e envia o orçamento
    tela = entrar(qtbot, estacao, "mecanico")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)

    def diagnostico(d):
        digitar(qtbot, d.texto, "Pastilhas de freio gastas")
        escolher(d.cb_serv, "Revisão de freios")
        clicar_dica(qtbot, d, "Adicionar serviço à lista")
        escolher(d.cb_peca, "Pastilha de freio")
        clicar_dica(qtbot, d, "Adicionar peça à lista")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(diagnostico)
    clicar(qtbot, janela, "Registrar diagnóstico")
    qtbot.waitUntil(lambda: "Enviar orçamento ao gerente" in botoes(janela), timeout=ESPERA)
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Enviar orçamento ao gerente")
    qtbot.waitUntil(lambda: cenario.status(os_id) == S.AGUARDANDO_GERENTE, timeout=ESPERA)

    # gerente: aprova o orçamento
    tela = entrar(qtbot, estacao, "gerente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    assert janela.total.text().replace("\xa0", " ") == "R$ 260,00"
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Aprovar orçamento")
    qtbot.waitUntil(lambda: cenario.status(os_id) == S.AGUARDANDO_CLIENTE, timeout=ESPERA)

    # atendente: registra que o cliente aprovou
    tela = entrar(qtbot, estacao, "atendente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)

    def decisao(d):
        escolher(d.escolha, "Aprovou")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(decisao)
    clicar(qtbot, janela, "Registrar decisão do cliente")
    qtbot.waitUntil(lambda: cenario.status(os_id) == S.EM_EXECUCAO, timeout=ESPERA)

    # mecânico: registra a execução (baixa o estoque) e conclui
    estoque_antes = cenario.estoque(4)
    tela = entrar(qtbot, estacao, "mecanico")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    ao_abrir_dialogo(lambda d: qtbot.mouseClick(d.ok, Qt.LeftButton))
    clicar(qtbot, janela, "Registrar execução")
    qtbot.waitUntil(lambda: cenario.estoque(4) == estoque_antes - 1, timeout=ESPERA)
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Concluir serviço")
    qtbot.waitUntil(lambda: cenario.status(os_id) == S.CONCLUIDA, timeout=ESPERA)

    # atendente: avisa o cliente, recebe e entrega
    tela = entrar(qtbot, estacao, "atendente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Avisar cliente")
    esperar_aviso(qtbot, janela, "Aviso ao cliente registrado")

    def pagamento(d):
        escolher(d.campos["f"].controle, "PIX")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(pagamento)
    clicar(qtbot, janela, "Registrar pagamento")
    esperar_aviso(qtbot, janela, "Pagamento registrado.")
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Entregar veículo e encerrar")
    esperar_aviso(qtbot, janela, "Veículo entregue. OS encerrada.")
    assert cenario.status(os_id) == S.ENCERRADA
    assert janela.selo.text() == "Encerrada"


# ------------------------------------------------------------------ CT-S03
def test_CT_S03_entrega_sem_pagamento_bloqueada(qtbot, estacao, cenario):
    """RF31, RN07: o aviso aparece na tela e a OS continua Concluída."""
    os_id = cenario.concluida()
    tela = entrar(qtbot, estacao, "atendente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Entregar veículo e encerrar")
    esperar_aviso(qtbot, janela, "Entrega bloqueada: pagamento não registrado (RN07).")
    assert cenario.status(os_id) == S.CONCLUIDA
    assert janela.selo.text() == "Concluída"


# ------------------------------------------------------------------ CT-S04
def test_CT_S04_exportar_orcamento_em_pdf(qtbot, estacao, cenario, tmp_path, monkeypatch):
    """RF17: o atendente exporta o orçamento aprovado; o arquivo PDF é criado com os itens e o total."""
    os_id = cenario.aprovada_pelo_gerente()
    destino = tmp_path / f"orcamento_OS{os_id}.pdf"
    # a janela "Salvar como" é do sistema operacional: o teste informa o caminho no lugar do funcionário
    monkeypatch.setattr(componentes.QFileDialog, "getSaveFileName", lambda *a, **k: (str(destino), "PDF (*.pdf)"))
    tela = entrar(qtbot, estacao, "atendente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    # depois de salvar, o sistema pergunta se quer abrir o PDF: o robô responde "Cancelar"
    ao_abrir_dialogo(lambda d: qtbot.mouseClick(d.cancelar, Qt.LeftButton))
    clicar(qtbot, janela, "Exportar orçamento (PDF)")
    qtbot.waitUntil(destino.exists, timeout=ESPERA)
    conteudo = destino.read_bytes()
    assert conteudo.startswith(b"%PDF")
    texto = conteudo.decode("latin-1")
    assert "Revis" in texto and "Pastilha de freio" in texto and "260,00" in texto


# ------------------------------------------------------------------ CT-S05
def test_CT_S05_avisar_cliente(qtbot, estacao, cenario):
    """RF29: a mensagem vai para a área de transferência e a data do aviso fica na OS."""
    os_id = cenario.concluida()
    tela = entrar(qtbot, estacao, "atendente")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    confirmar_dialogo(qtbot)
    clicar(qtbot, janela, "Avisar cliente")
    esperar_aviso(qtbot, janela, "Aviso ao cliente registrado na OS.")
    copiado = QApplication.clipboard().text()
    assert "Carlos" in copiado and "ABC1D23" in copiado
    assert cenario.c.os.get_os(os_id).data_aviso_cliente


# ------------------------------------------------------------------ CT-S06
def test_CT_S06_filtros_da_consulta_de_os(qtbot, estacao, cenario):
    """RF13: o filtro por status e por placa mostra só as OS certas; Limpar filtros volta a mostrar todas."""
    a = cenario.aberta()
    b = cenario.aguardando_gerente()
    veiculo = cenario.c.cadastro.salvar_veiculo(cenario.atendente, 1, "XYZ9K87", "Ford", "Ka", "2015", "90000")
    c = cenario.c.os.abrir_os(cenario.atendente, 1, veiculo.id, "Luz do motor acesa", 90100)
    tela = entrar(qtbot, estacao, "atendente")
    pg = ir_para(qtbot, tela, "Ordens de serviço")
    ids = lambda: sorted(o.id for o in pg.tabela.modelo.visiveis)
    esperar_linhas(qtbot, pg.tabela, lambda objs: len(objs) == 3)

    escolher(pg.status, "Aguardando gerente")
    qtbot.waitUntil(lambda: ids() == [b], timeout=ESPERA)
    escolher(pg.status, "Todos os status")
    digitar(qtbot, pg.placa, "XYZ")
    qtbot.waitUntil(lambda: ids() == [c], timeout=ESPERA)
    clicar(qtbot, pg, "Limpar filtros")
    qtbot.waitUntil(lambda: ids() == sorted([a, b, c]), timeout=ESPERA)


# ------------------------------------------------------------------ CT-S07
def test_CT_S07_abrir_os_e_diagnosticar_em_ate_3_telas(qtbot, estacao, cenario):
    """RNF01: cada funcionário passa por no máximo 3 janelas para abrir a OS e para registrar o diagnóstico."""
    janelas = {"atendente": 0, "mecanico": 0}

    tela = entrar(qtbot, estacao, "atendente")
    pg = ir_para(qtbot, tela, "Ordens de serviço")

    def nova_os(d):
        janelas["atendente"] += 1                       # janela 1: Nova ordem de serviço
        escolher(d.cliente, "Carlos Mendes")
        digitar(qtbot, d.problema, "Barulho na suspensão")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(nova_os)
    clicar_acao(qtbot, pg, "Nova OS")
    qtbot.waitUntil(lambda: bool(tela.janelas_os()), timeout=ESPERA)
    janelas["atendente"] += len(tela.janelas_os())     # janela 2: a OS, aberta sozinha
    os_id = tela.janelas_os()[0].os_id

    tela = entrar(qtbot, estacao, "mecanico")
    janela = abrir_pela_lista(qtbot, tela, painel(tela), os_id)
    janelas["mecanico"] += 1                            # janela 1: a OS

    def classificar(d):
        janelas["mecanico"] += 1                        # janela 2: Classificar atendimento
        escolher(d.campos["tipo"].controle, "Avaliação completa")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(classificar)
    clicar(qtbot, janela, "Classificar atendimento")
    qtbot.waitUntil(lambda: "Registrar diagnóstico" in botoes(janela), timeout=ESPERA)

    def diagnostico(d):
        janelas["mecanico"] += 1                        # janela 3: Registrar diagnóstico
        digitar(qtbot, d.texto, "Amortecedores gastos")
        escolher(d.cb_serv, "Troca de amortecedores")
        clicar_dica(qtbot, d, "Adicionar serviço à lista")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(diagnostico)
    clicar(qtbot, janela, "Registrar diagnóstico")
    qtbot.waitUntil(lambda: cenario.c.os.get_diagnostico(os_id) is not None, timeout=ESPERA)
    assert janelas["atendente"] <= 3 and janelas["mecanico"] <= 3, janelas


# ------------------------------------------------------------------ CT-S08
def test_CT_S08_login_so_pelo_teclado(qtbot, estacao):
    """RNF13: com o servidor já informado, o cursor começa no login; Tab vai para a senha e Enter entra."""
    estacao.janela.activateWindow()
    tela = estacao.tela
    qtbot.waitUntil(lambda: QApplication.focusWidget() is tela.login, timeout=ESPERA)
    digitar(qtbot, QApplication.focusWidget(), "gerente")
    qtbot.keyClick(QApplication.focusWidget(), Qt.Key_Tab)
    assert QApplication.focusWidget() is tela.senha
    digitar(qtbot, QApplication.focusWidget(), "123")
    qtbot.keyClick(QApplication.focusWidget(), Qt.Key_Return)
    qtbot.waitUntil(lambda: estacao.usuario is not None, timeout=ESPERA)
    assert estacao.usuario.login == "gerente"


# ------------------------------------------------------------------ CT-S09
def test_CT_S09_duas_estacoes_ao_mesmo_tempo(qtbot, nova_estacao):
    """RNF15: a OS aberta na estação do balcão aparece sozinha no painel da estação da oficina em até 30 segundos."""
    balcao, oficina = nova_estacao(), nova_estacao()
    tela_oficina = entrar(qtbot, oficina, "mecanico")
    tela_balcao = entrar(qtbot, balcao, "atendente")
    pg = ir_para(qtbot, tela_balcao, "Ordens de serviço")

    def nova_os(d):
        escolher(d.cliente, "Carlos Mendes")
        digitar(qtbot, d.problema, "Barulho no motor")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(nova_os)
    clicar_acao(qtbot, pg, "Nova OS")
    qtbot.waitUntil(lambda: bool(tela_balcao.janelas_os()), timeout=ESPERA)
    os_id = tela_balcao.janelas_os()[0].os_id
    inicio = time.monotonic()
    # ninguém clica em Atualizar na oficina: o painel se atualiza sozinho
    qtbot.waitUntil(lambda: any(o.id == os_id for o in painel(tela_oficina).tabela.modelo.visiveis), timeout=31000)
    assert time.monotonic() - inicio <= 31


# ------------------------------------------------------------------ CT-S10
def test_CT_S10_pedido_para_o_estoque_compra_e_recebimento(qtbot, estacao, cenario):
    """RF22, RF23: o atendente pede a peça em Peças e serviços; o gerente compra e recebe; o estoque sobe."""
    antes = cenario.estoque(1)                       # Amortecedor dianteiro: 0 em estoque, mínimo 2
    tela = entrar(qtbot, estacao, "atendente")
    pg = ir_para(qtbot, tela, "Peças e serviços")
    digitar(qtbot, pg.busca, "amortecedor")
    esperar_linhas(qtbot, pg.tp, lambda objs: [p.id for p in objs] == [1])
    ao_abrir_dialogo(lambda d: qtbot.mouseClick(d.ok, Qt.LeftButton))   # aceita a quantidade sugerida, sem OS
    clicar_linha(qtbot, pg.tp, 1, duplo=True)
    esperar_aviso(qtbot, estacao.janela, "registrada para o estoque")
    sol = cenario.c.compras.get_solicitacoes()[0]
    assert (sol.os_id, sol.quantidade, sol.solicitante_id) == (None, 2, cenario.atendente.id)

    tela = entrar(qtbot, estacao, "gerente")
    pg = ir_para(qtbot, tela, "Compras")
    clicar_linha(qtbot, pg.tabela, sol.id)

    def comprar(d):
        escolher(d.campos["f"].controle, "Auto Peças Triângulo")
        qtbot.mouseClick(d.ok, Qt.LeftButton)
    ao_abrir_dialogo(comprar)
    clicar(qtbot, pg, "Registrar compra")
    esperar_aviso(qtbot, estacao.janela, "Compra registrada.")
    esperar_linhas(qtbot, pg.tabela, lambda objs: any(o.id == sol.id and o.situacao == SC.COMPRADA for o in objs))
    clicar_linha(qtbot, pg.tabela, sol.id)
    clicar(qtbot, pg, "Registrar recebimento")
    esperar_aviso(qtbot, estacao.janela, "Recebimento registrado; estoque atualizado.")
    assert cenario.estoque(1) == antes + 2
