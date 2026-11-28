"""Pré-condições e ações comuns dos testes de sistema pela interface (CT-S01 a CT-S10), com o pytest-qt.

Cada teste sobe um servidor central de verdade em 127.0.0.1 (porta livre, banco novo em memória) e abre uma ou mais
estações (App, a mesma janela que o funcionário usa). O robô digita nos campos, clica nos botões, responde às janelas
de diálogo e confere o que aparece na tela, como o Selenium faria num sistema web.

As telas rodam sem abrir janela no monitor (QT_QPA_PLATFORM=offscreen) e sem animações; as preferências (tema e
endereço do servidor) vão para uma pasta temporária, para não mexer nas do computador.
"""
import os
import tempfile
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["OFICINAFACIL_SEM_ANIMACAO"] = "1"
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="oficinafacil_testes_")

import pytest
from PySide6.QtCore import QCoreApplication, QEvent, Qt, QTimer
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from oficinafacil.apresentacao.app import App
from oficinafacil.apresentacao.componentes import Botao, Toast
from oficinafacil.apresentacao.tela_login import TelaLogin
from oficinafacil.comunicacao.servidor import iniciar_em_segundo_plano
from oficinafacil.controle.controladores import Controladores
from oficinafacil.persistencia.conexao import Conexao

ESPERA = 5000          # ms: tempo máximo para a tela responder
SEM_RESPOSTA = 10      # s: diálogo aberto por mais tempo que isso, sem o robô responder, reprova o teste


@pytest.fixture(autouse=True)
def vigia_de_dialogos(qapp):
    """Um diálogo que o roteiro não esperava (ou que abriu duas vezes) bloquearia a bateria: o vigia o fecha
    depois de 10 s e reprova o teste, com o título da janela esquecida."""
    esquecidos, abertos = [], {}

    def vigiar():
        d = QApplication.activeModalWidget()
        if d is None:
            return
        inicio = abertos.setdefault(id(d), time.monotonic())
        if time.monotonic() - inicio > SEM_RESPOSTA:
            esquecidos.append(d.windowTitle())
            d.reject()
    relogio = QTimer()
    relogio.timeout.connect(vigiar)
    relogio.start(500)
    yield
    relogio.stop()
    assert not esquecidos, f"Diálogo aberto sem resposta do roteiro: {esquecidos}"


# ------------------------------------------------------------------ pré-condições
@pytest.fixture
def servidor():
    """Servidor central em 127.0.0.1, numa porta livre, com o banco novo (usuários, catálogo e um cliente)."""
    conn = Conexao(":memory:").conectar(varias_linhas=True)
    ctrl = Controladores(conn)
    srv = iniciar_em_segundo_plano("127.0.0.1", 0, ctrl)
    srv.endereco = f"127.0.0.1:{srv.server_address[1]}"
    srv.ctrl, srv.conn = ctrl, conn          # usados só para montar pré-condições e conferir o banco
    yield srv
    srv.shutdown()
    srv.server_close()
    conn.close()


@pytest.fixture
def nova_estacao(qtbot, servidor):
    """Fábrica de estações: cada chamada abre uma estação de trabalho na tela de login, já com o endereço do servidor."""
    abertas = []

    def abrir():
        app = App(servidor=servidor.endereco)
        qtbot.addWidget(app.janela)
        app.janela.show()
        qtbot.waitExposed(app.janela)
        abertas.append(app)
        return app
    yield abrir
    for app in abertas:
        if app.usuario and app.tela is not None:
            for j in app.tela.janelas_os():
                j.close()


@pytest.fixture
def estacao(nova_estacao):
    return nova_estacao()


# ------------------------------------------------------------------ ações do robô
def digitar(qtbot, campo, texto):
    """Digita o texto tecla por tecla no campo. Letras acentuadas (ã, ç, é) vão como evento de teclado com o
    caractere, porque o keyClicks do QtTest só aceita os caracteres ASCII."""
    for ch in texto:
        if ord(ch) < 128:
            qtbot.keyClicks(campo, ch)
        else:
            for tipo in (QEvent.KeyPress, QEvent.KeyRelease):
                QApplication.sendEvent(campo, QKeyEvent(tipo, 0, Qt.NoModifier, ch))


def entrar(qtbot, app, login, senha="123"):
    """Sai do usuário atual (botão Sair), digita login e senha e clica em Entrar."""
    if app.usuario:
        qtbot.mouseClick(app.tela.lateral.sair, Qt.LeftButton)
    tela = app.tela
    assert isinstance(tela, TelaLogin)
    tela.login.clear()
    digitar(qtbot, tela.login, login)
    tela.senha.clear()
    digitar(qtbot, tela.senha, senha)
    qtbot.mouseClick(tela.entrar_btn, Qt.LeftButton)
    qtbot.waitUntil(lambda: app.usuario is not None and app.usuario.login == login, timeout=ESPERA)
    return app.tela


def ir_para(qtbot, tela, nome):
    """Clica no item do menu lateral com esse nome e devolve a página aberta."""
    botao = next(b for b in tela.lateral.botoes if b.text().strip() == nome)
    qtbot.mouseClick(botao, Qt.LeftButton)
    return tela.paginas[tela.pagina_atual()]


def menu(tela):
    return [b.text().strip() for b in tela.lateral.botoes]


def _limpar_excluidos():
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def botoes(raiz):
    """Textos dos botões visíveis (por exemplo, a barra de ações da janela da OS)."""
    _limpar_excluidos()
    return [b.text().strip() for b in raiz.findChildren(Botao) if b.isVisibleTo(raiz.window())]


def clicar(qtbot, raiz, texto):
    """Espera o botão com esse texto aparecer na tela (até 5 s) e clica nele."""
    def achar():
        _limpar_excluidos()
        return [b for b in raiz.findChildren(Botao) if b.text().strip() == texto and b.isVisibleTo(raiz.window())]
    try:
        qtbot.waitUntil(lambda: bool(achar()), timeout=ESPERA)
    except AssertionError:
        raise AssertionError(f"Botão '{texto}' não encontrado. Botões na tela: {botoes(raiz)}") from None
    qtbot.mouseClick(achar()[0], Qt.LeftButton)


def clicar_dica(qtbot, raiz, dica):
    """Clica no botão pela dica (o texto que aparece ao passar o mouse), quando há dois botões com o mesmo nome."""
    _limpar_excluidos()
    alvo = [b for b in raiz.findChildren(Botao) if b.toolTip() == dica]
    assert alvo, f"Botão com a dica '{dica}' não encontrado."
    qtbot.mouseClick(alvo[0], Qt.LeftButton)


def clicar_acao(qtbot, pagina, texto):
    """Clica num botão do cabeçalho da página (Nova OS, Nova solicitação, Solicitar compra...)."""
    botao = next(b for b in pagina.acoes_cabecalho() if b.text().strip() == texto)
    qtbot.mouseClick(botao, Qt.LeftButton)


def ao_abrir_dialogo(acao, excluir=None, prazo=ESPERA):
    """Quando a próxima janela de diálogo abrir, executa acao(dialogo): o funcionário preenchendo a janela.
    Deve ser chamado ANTES do clique que abre o diálogo (o diálogo bloqueia até ser respondido)."""
    estado = {"dialogo": None, "tempo": 0}

    def tentar():
        d = QApplication.activeModalWidget()
        if d is not None and d is not excluir and d.isVisible():
            estado["dialogo"] = d
            acao(d)
            return
        estado["tempo"] += 25
        if estado["tempo"] < prazo:
            QTimer.singleShot(25, tentar)
    QTimer.singleShot(0, tentar)
    return estado


def escolher(combo, texto):
    """Escolhe na caixa de seleção a opção que contém o texto."""
    i = next((i for i in range(combo.count()) if texto in combo.itemText(i)), -1)
    assert i >= 0, f"Opção '{texto}' não encontrada: {[combo.itemText(i) for i in range(combo.count())]}"
    combo.setCurrentIndex(i)


def confirmar_dialogo(qtbot):
    """Responde 'sim' (botão principal) ao próximo diálogo de confirmação."""
    return ao_abrir_dialogo(lambda d: qtbot.mouseClick(d.ok, Qt.LeftButton))


def esperar_linhas(qtbot, tabela, condicao=lambda objs: bool(objs)):
    qtbot.waitUntil(lambda: condicao(tabela.modelo.visiveis), timeout=ESPERA)
    return tabela.modelo.visiveis


def clicar_linha(qtbot, tabela, obj_id, duplo=False):
    """Clica (ou dá duplo clique) na linha da tabela cujo objeto tem esse id."""
    esperar_linhas(qtbot, tabela, lambda objs: any(getattr(o, "id", None) == obj_id for o in objs))
    linha = next(i for i, o in enumerate(tabela.modelo.visiveis) if o.id == obj_id)
    view = tabela.view
    idx = view.model().index(linha, 1)
    view.scrollTo(idx)
    pos = view.visualRect(idx).center()
    qtbot.mouseClick(view.viewport(), Qt.LeftButton, pos=pos)
    if duplo:
        qtbot.mouseDClick(view.viewport(), Qt.LeftButton, pos=pos)


def janela_da_os(qtbot, tela, os_id):
    qtbot.waitUntil(lambda: any(j.os_id == os_id for j in tela.janelas_os()), timeout=ESPERA)
    return next(j for j in tela.janelas_os() if j.os_id == os_id)


def avisos(janela):
    """Textos dos avisos rápidos (toasts) mostrados na janela."""
    return [t.accessibleName() for t in janela.findChildren(Toast)]


def esperar_aviso(qtbot, janela, trecho):
    qtbot.waitUntil(lambda: any(trecho in a for a in avisos(janela)), timeout=ESPERA)


# ------------------------------------------------------------------ pré-condições pelo controlador
class Cenario:
    """Monta a OS na etapa que o roteiro pede, direto no servidor (pré-condição, não é o que está sendo testado)."""

    def __init__(self, srv):
        c = self.c = srv.ctrl
        self.conn = srv.conn
        self.gerente = c.auth.autenticar("gerente", "123")
        self.atendente = c.auth.autenticar("atendente", "123")
        self.mecanico = c.auth.autenticar("mecanico", "123")

    def aberta(self, problema="Barulho na suspensão", km=148600):
        return self.c.os.abrir_os(self.atendente, 1, 1, problema, km)

    def aguardando_gerente(self, servicos=((3, 1),), pecas=((4, 1),)):
        os_id = self.aberta()
        self.c.os.classificar(self.atendente, os_id, False, self.mecanico.id)
        self.c.os.registrar_diagnostico(self.mecanico, os_id, "Pastilhas gastas", list(servicos), list(pecas))
        self.c.os.enviar_orcamento(self.mecanico, os_id)
        return os_id

    def aprovada_pelo_gerente(self):
        os_id = self.aguardando_gerente()
        self.c.orcamento.aprovar(self.gerente, os_id)
        return os_id

    def concluida(self):
        os_id = self.aprovada_pelo_gerente()
        self.c.orcamento.registrar_decisao_cliente(self.atendente, os_id, True)
        self.c.os.registrar_execucao(self.mecanico, os_id)
        self.c.os.concluir_servico(self.mecanico, os_id)
        return os_id

    def status(self, os_id):
        return self.c.os.get_os(os_id).status

    def estoque(self, peca_id):
        return self.conn.execute("SELECT qtd_estoque FROM peca WHERE id = ?", (peca_id,)).fetchone()[0]


@pytest.fixture
def cenario(servidor):
    return Cenario(servidor)
