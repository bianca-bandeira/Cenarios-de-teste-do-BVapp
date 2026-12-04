
import pytest
import json
from pathlib import Path

from faker import Faker
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

fake = Faker()
class TestManterComprovante:

# ---------------------------------------------------------------
# CONFIGURAÇÕES DOS TESTES
# ---------------------------------------------------------------

    def setup_method(self, method):
        self.fake = Faker("pt_BR")
        self.preparar_dados_do_cenario(method.__name__)

        self.driver = webdriver.Chrome()
        self.driver.maximize_window()

        self.wait = WebDriverWait(self.driver, 10)


    def preparar_dados_do_cenario(self, nome_teste):
        """Cada cenário recebe seus próprios dados iniciais no JSON."""

        caminho = (
            Path(__file__).resolve().parents[1]
            / "dados"
            / "comprovantes.json"
        )

        parcelas = [
            {
                "id": 1,
                "numero": 1,
                "valor": 300.0,
                "vencimento": "2026-11-10",
                "status": "Aberta"
            },
            {
                "id": 2,
                "numero": 2,
                "valor": 300.0,
                "vencimento": "2026-11-10",
                "status": "Atrasada"
            },
            {
                "id": 3,
                "numero": 3,
                "valor": 300.0,
                "vencimento": "2026-11-10",
                "status": "Aberta"
            },
        ]

        comprovantes = []

        def adicionar(id_comprovante, id_parcela, nome, status):
            comprovantes.append({
                "id": id_comprovante,
                "id_parcela": id_parcela,
                "arquivo": "comprovante_novembro.pdf",
                "nome": nome,
                "observacoes": "Pagamento via Pix",
                "status": status,
                "data_envio": "09/11/2026",
                "removido": False,
            })

        if nome_teste in {
            "test_a1_consultar_comprovante",
            "test_a2_editar_comprovante",
            "test_a3_remover_comprovante",
        }:
            adicionar(1, 1, "Comprovante de novembro", "Em análise")

        elif nome_teste == "test_a7_impedir_alteracao_comprovante_aprovado":
            adicionar(1, 1, "Comprovante aprovado", "Aprovado")

        elif nome_teste == "test_a8_impedir_alteracao_comprovante_rejeitado":
            adicionar(1, 3, "Comprovante rejeitado", "Rejeitado")

        elif nome_teste == "test_a9_impedir_remocao_comprovante_parcela_paga":
            parcelas[2]["status"] = "Paga"
            adicionar(1, 3, "Comprovante da parcela paga", "Aprovado")

        elif nome_teste == "baseline":
            parcelas[2]["status"] = "Paga"

        dados = {
            "contas": [{
                "id": 1,
                "nome": "Mensalidade novembro/2026",
                "cooperado": "Carlos Mendes",
                "parcelas": parcelas,
            }],
            "comprovantes": comprovantes,
        }

        caminho.parent.mkdir(parents=True, exist_ok=True)

        caminho.write_text(
            json.dumps(dados, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

        if comprovantes:
            pasta_media = (
                caminho.parent.parent
                / "media"
                / "comprovantes"
            )

            pasta_media.mkdir(parents=True, exist_ok=True)

            (
                pasta_media / "comprovante_novembro.pdf"
            ).write_bytes(
                b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
            )
    def teardown_method(self):
        try:
            if hasattr(self, "driver"):
                self.driver.quit()
        finally:
            self.preparar_dados_do_cenario("baseline")

# ---------------------------------------------------------------
# MÉTODOS AUXILIARES
# ---------------------------------------------------------------

    def acessar_contas(self):
        self.driver.get("http://127.0.0.1:8000/contas/")

    def abrir_formulario(self, parcela="1"):
        self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, f'[data-testid="anexar-{parcela}"]')
            )
        ).click()

        self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="form-comprovante"]')
            )
        )

    def criar_arquivo_temporario(self, tmp_path, nome_arquivo=None):
        """Cria um arquivo local de teste, sem depender de seleção manual."""

        if nome_arquivo is None:
            nome_arquivo = self.fake.file_name(extension="pdf")

        caminho = tmp_path / nome_arquivo

        if caminho.suffix.lower() == ".pdf":
            conteudo = (
                b"%PDF-1.4\n"
                b"1 0 obj<<>>endobj\n"
                b"trailer<<>>\n"
                b"%%EOF"
            )

        elif caminho.suffix.lower() == ".png":
            import base64

            conteudo = base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jXioAAAAASUVORK5CYII="
            )

        else:
            conteudo = b"Arquivo ficticio para teste"

        caminho.write_bytes(conteudo)

        return str(caminho)


    def criar_pdf_temporario(self, tmp_path, nome_arquivo=None):
        return self.criar_arquivo_temporario(
            tmp_path,
            nome_arquivo
        )
    
    def preencher_comprovante(self, caminho_arquivo, nome_arquivo, observacoes=""):
        self.driver.find_element(By.NAME, "arquivo").send_keys(caminho_arquivo)
        self.driver.find_element(By.NAME, "nome_arquivo").send_keys(nome_arquivo)
        if observacoes:
            self.driver.find_element(By.NAME, "observacoes").send_keys(observacoes)

    def salvar_comprovante(self):
        self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="salvar-comprovante"]'
        ).click()

# ===============================================================
# UC001 - MANTER COMPROVANTE DE PAGAMENTO
# ===============================================================

    '''
    Objetivo: Permitir que o cooperado anexe, consulte, substitua
    e remova os comprovantes de pagamento das suas mensalidades.

    Requisito: RF050401

    Ator: Cooperado

    Autor: Bianca Rodrigues Bandeira
    '''

# ---------------------------------------------------------------
# 🟢 [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------

    # Pré-condição: o cooperado "Carlos Mendes" está autenticado
    # e possui uma conta da mensalidade "Mensalidade novembro/2026"
    # com status "Aberta", não paga e não removida.
    #
    # O pagamento é feito fora da plataforma.

    def test_fp_anexar_comprovante(self, tmp_path):

        # Preparação do arquivo utilizado no teste.
        arquivo = self.criar_pdf_temporario(
            tmp_path,
            "comprovante_novembro.pdf"
        )

        # 1 - O ator acessa a sua conta referente à mensalidade,
        # seleciona a parcela e escolhe a opção de anexar comprovante.

        self.acessar_contas()
        self.abrir_formulario("1")

        # 2 - O sistema exibe o formulário com os campos:
        # - Parcela (já identificada)
        # - Arquivo (obrigatório)
        # - Nome do arquivo (obrigatório)
        # - Observações (opcional)
        # - Opção "Salvar"

        assert self.driver.find_element(
            By.NAME, "arquivo"
        ).is_displayed()

        assert self.driver.find_element(
            By.NAME, "nome_arquivo"
        ).is_displayed()

        assert self.driver.find_element(
            By.NAME, "observacoes"
        ).is_displayed()

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="salvar-comprovante"]'
        ).is_displayed()

        # 3 - O ator seleciona o arquivo "comprovante_novembro.pdf",
        # informa o nome "Comprovante de novembro" e a observação
        # "Pagamento via Pix" e seleciona "Salvar". [A4] [A5]

        self.preencher_comprovante(
            str(arquivo),
            "Comprovante de novembro",
            "Pagamento via Pix"
        )

        self.salvar_comprovante()

        # 4 - O sistema valida os dados e registra o comprovante
        # com o status "Em análise". [RN1] [RN3]

        mensagem = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="mensagem"]')
            )
        )

        assert "Comprovante enviado com sucesso" in mensagem.text

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-comprovante"]'
        ).text == "Em análise"

        # 5 - O sistema mantém a parcela com o status "Aberta"
        # e exibe uma mensagem de sucesso. [RN3]

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-parcela"]'
        ).text == "Aberta"

# ---------------------------------------------------------------
# 🟠 [A1] - CONSULTAR COMPROVANTE
# ---------------------------------------------------------------

    def test_a1_consultar_comprovante(self):

        # Pré-condição: Carlos Mendes possui um comprovante
        # previamente cadastrado para a parcela 1.

        # 1 - O ator acessa a página de contas.

        self.acessar_contas()

        # 2 - O sistema exibe a listagem das contas vinculadas
        # ao cooperado, suas parcelas e os comprovantes associados.

        comprovante = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="comprovante"]')
            )
        )

        assert comprovante.is_displayed()

        # 3 - O ator localiza a conta "Mensalidade novembro/2026",
        # identifica a parcela 1 e o comprovante "Comprovante de novembro".

        assert "Mensalidade novembro/2026" in self.driver.page_source

        assert "Parcela 1" in self.driver.page_source

        assert "Comprovante de novembro" in comprovante.text

        # 4 - O sistema apresenta os dados do comprovante,
        # incluindo nome, data de envio e status "Em análise".

        assert "Em análise" in comprovante.text

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="data-envio"]'
        ).text

        # 5 - O ator seleciona o comprovante para visualizá-lo.

        self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="visualizar-comprovante"]'
        ).click()

        # 6 - O sistema exibe o arquivo "comprovante_novembro.pdf".

        arquivo = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="arquivo-comprovante"]')
            )
        )

        assert arquivo.is_displayed()

# ---------------------------------------------------------------
# 🟠 [A2] - EDITAR COMPROVANTE
# ---------------------------------------------------------------

    def test_a2_editar_comprovante(self, tmp_path):

        # Pré-condição: existe um comprovante com status "Em análise".

        arquivo = self.criar_arquivo_temporario(
            tmp_path,
            "comprovante_novembro_v2.png"
        )

        # 1 - O ator consulta o comprovante [A1]
        # e escolhe a opção de editar. [RN5]

        self.acessar_contas()

        self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="editar-comprovante"]'
        ).click()

        # 2 - O sistema exibe o formulário preenchido
        # com os dados atuais do comprovante.

        formulario = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="form-comprovante"]')
            )
        )

        assert formulario.is_displayed()

        # 3 - O ator troca o arquivo por
        # "comprovante_novembro_v2.png", altera o nome e a observação
        # e seleciona "Salvar".

        campo_arquivo = self.driver.find_element(By.NAME, "arquivo")
        campo_arquivo.send_keys(str(arquivo))

        campo_nome = self.driver.find_element(By.NAME, "nome_arquivo")
        campo_nome.clear()
        campo_nome.send_keys("Comprovante de novembro (corrigido)")

        campo_observacoes = self.driver.find_element(By.NAME, "observacoes")
        campo_observacoes.clear()
        campo_observacoes.send_keys("Segunda via do Pix")

        self.salvar_comprovante()

        # 4 - O sistema valida os dados, salva as alterações
        # e mantém o status do comprovante como "Em análise".

        mensagem = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="mensagem"]')
            )
        )

        assert "Comprovante atualizado com sucesso" in mensagem.text

        # 5 - O ator consulta novamente o comprovante e verifica
        # que o arquivo, o nome e as observações são os novos.

        comprovante = self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="comprovante"]'
        )

        assert "Comprovante de novembro (corrigido)" in comprovante.text

        assert "Segunda via do Pix" in comprovante.text

        assert "Em análise" in comprovante.text

# ---------------------------------------------------------------
# 🟠 [A3] - REMOVER COMPROVANTE
# ---------------------------------------------------------------

    def test_a3_remover_comprovante(self):

        # Pré-condição: existe um comprovante com status "Em análise".

        # 1 - O ator consulta o comprovante [A1]
        # e escolhe a opção de remover.

        self.acessar_contas()

        self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="remover-comprovante"]'
        ).click()

        # 2 - O sistema pede a confirmação da remoção.

        confirmacao = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="confirmacao-remocao"]')
            )
        )

        assert confirmacao.is_displayed()

        # 3 - O ator confirma.

        self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="confirmar-remocao"]'
        ).click()

        # 4 - O sistema remove logicamente o comprovante. [RN6]

        mensagem = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="mensagem"]')
            )
        )

        assert "Comprovante removido com sucesso" in mensagem.text

        # 5 - O ator acessa a listagem e verifica que o
        # comprovante removido não aparece.

        self.acessar_contas()

        comprovantes = self.driver.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="comprovante"]'
        )

        assert not any(
            "Comprovante de novembro" in item.text
            for item in comprovantes
        )

        # 6 - O ator verifica que a parcela continua com
        # o status "Aberta".

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-parcela"]'
        ).text == "Aberta"

# ---------------------------------------------------------------
# 🟠 [A4] - ANEXAR SEM OBSERVAÇÕES
# ---------------------------------------------------------------

    def test_a4_anexar_sem_observacoes(self, tmp_path):

        # 1 - O ator preenche somente arquivo e nome,
        # deixando as observações vazias.

        arquivo = self.criar_pdf_temporario(
            tmp_path,
            "comprovante_novo.pdf"
        )

        self.acessar_contas()
        self.abrir_formulario("1")

        self.preencher_comprovante(
            str(arquivo),
            "Comprovante sem observações"
        )

        # 2 - O sistema registra o comprovante normalmente,
        # com o status "Em análise". [RN1]

        self.salvar_comprovante()

        mensagem = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="mensagem"]')
            )
        )

        assert "Comprovante enviado com sucesso" in mensagem.text

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-comprovante"]'
        ).text == "Em análise"

# ---------------------------------------------------------------
# 🟠 [A5] - ANEXAR EM PARCELA ATRASADA
# ---------------------------------------------------------------

    def test_a5_anexar_em_parcela_atrasada(self, tmp_path):

        # 1 - O ator seleciona uma parcela de mensalidade
        # com o status "Atrasada".
        arquivo = self.criar_pdf_temporario(
            tmp_path,
            "comprovante_atrasado.pdf"
        )

        self.acessar_contas()
        self.abrir_formulario("2")

        # 2 - O sistema registra o comprovante com status
        # "Em análise" e a parcela continua "Atrasada"
        # até a validação do tesoureiro. [RN2] [RN3]

        self.preencher_comprovante(
            str(arquivo),
            "Comprovante de parcela atrasada"
        )

        self.salvar_comprovante()

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-comprovante"]'
        ).text == "Em análise"

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="parcela-2"] [data-testid="status-parcela"]'
        ).text == "Atrasada"

# ---------------------------------------------------------------
# 🟠 [A6] - NOVO ENVIO APÓS REMOÇÃO
# ---------------------------------------------------------------

    def test_a6_novo_envio_apos_remocao(self, tmp_path):

        # Pré-condição: o comprovante anterior foi removido [A3].

        # 1 - Depois de remover o comprovante, o ator pode
        # anexar um novo comprovante à mesma parcela.
        arquivo = self.criar_pdf_temporario(
            tmp_path,
            "comprovante_novo.pdf"
        )

        self.acessar_contas()
        self.abrir_formulario("1")

        self.preencher_comprovante(
            str(arquivo),
            "Novo comprovante de novembro"
        )

        self.salvar_comprovante()

        # 2 - O sistema registra o novo comprovante
        # com o status "Em análise". [RN4]

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-comprovante"]'
        ).text == "Em análise"

# ---------------------------------------------------------------
# 🟠 [A7] - ALTERAR OU REMOVER COMPROVANTE APROVADO
# ---------------------------------------------------------------

    def test_a7_impedir_alteracao_comprovante_aprovado(self):

        # 1 - O ator seleciona um comprovante com status
        # "Aprovado" e tenta editá-lo ou removê-lo.

        self.acessar_contas()

        comprovante = self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="comprovante-aprovado"]'
        )

        # 2 - O sistema não permite a alteração nem a remoção
        # e mantém o comprovante inalterado. [RN5] [RN6]

        assert "Aprovado" in comprovante.text

        assert not comprovante.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="editar-comprovante"]'
        )

        assert not comprovante.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="remover-comprovante"]'
        )

# ---------------------------------------------------------------
# 🟠 [A8] - ALTERAR OU REMOVER COMPROVANTE REJEITADO
# ---------------------------------------------------------------

    def test_a8_impedir_alteracao_comprovante_rejeitado(self, tmp_path):

        # 1 - O ator seleciona um comprovante com status
        # "Rejeitado" e tenta editá-lo ou removê-lo.

        self.acessar_contas()

        comprovante = self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="comprovante-rejeitado"]'
        )

        assert "Rejeitado" in comprovante.text

        # 2 - O sistema não permite a alteração nem a remoção.
        # [RN5] [RN6]

        assert not comprovante.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="editar-comprovante"]'
        )

        assert not comprovante.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="remover-comprovante"]'
        )

        # 3 - O ator anexa um novo comprovante à mesma parcela.

        arquivo = self.criar_pdf_temporario(
            tmp_path,
            "comprovante_novo.pdf"
        )

        self.abrir_formulario("3")

        self.preencher_comprovante(
            str(arquivo),
            "Novo comprovante após rejeição"
        )

        self.salvar_comprovante()

        # 4 - O sistema registra o novo comprovante
        # com o status "Em análise". [RN7]

        assert self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="status-comprovante"]'
        ).text == "Em análise"

# ---------------------------------------------------------------
# 🟠 [A9] - REMOVER COMPROVANTE QUE SUSTENTA PARCELA PAGA
# ---------------------------------------------------------------

    def test_a9_impedir_remocao_comprovante_parcela_paga(self):

        # 1 - O ator tenta remover o comprovante
        # de uma parcela com status "Paga".

        self.acessar_contas()

        comprovante = self.driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="comprovante-parcela-paga"]'
        )

        # 2 - O sistema não permite a remoção
        # e mantém o comprovante inalterado. [RN8]

        assert "Paga" in comprovante.text

        assert not comprovante.find_elements(
            By.CSS_SELECTOR,
            '[data-testid="remover-comprovante"]'
        )

# ---------------------------------------------------------------
# 🟣 [RN1] CAMPOS DO COMPROVANTE

# Parcela, arquivo e nome do arquivo são obrigatórios; observações é opcional.

# ---------------------------------------------------------------
# 🟣 [RN2] ESCOPO DO COOPERADO

# O cooperado só anexa comprovantes às suas próprias parcelas de mensalidade,
# e somente em parcelas não pagas e não removidas.

# ---------------------------------------------------------------
# 🟣 [RN3] STATUS INICIAL

# O comprovante enviado pelo cooperado nasce "Em análise" e a parcela mantém
# seu status (Aberta ou Atrasada) até a validação do tesoureiro.

# ---------------------------------------------------------------
# 🟣 [RN4] LIMITE POR PARCELA

# Só pode haver um comprovante "Em análise" por parcela por vez.

# ---------------------------------------------------------------
# 🟣 [RN5] EDIÇÃO

# O cooperado pode substituir arquivo, nome e observações apenas enquanto o
# comprovante estiver "Em análise".

# ---------------------------------------------------------------
# 🟣 [RN6] REMOÇÃO

# A remoção é lógica e o comprovante deixa de aparecer nas listagens. O
# cooperado só remove comprovantes "Em análise".

# ---------------------------------------------------------------
# 🟣 [RN7] COMPROVANTE REJEITADO

# Se o comprovante for rejeitado, o cooperado pode enviar um novo.

# ---------------------------------------------------------------
# 🟣 [RN8] PARCELA PAGA

# O comprovante que sustenta uma parcela já paga não pode ser removido.


# [DADOS] DADOS E RESULTADOS ESPERADOS
# ---------------------------------------------------------------

# Dados de teste (fictícios):
# - Cooperado: Carlos Mendes; parcela 1 da "Mensalidade novembro/2026",
#   R$ 300,00, vencimento 10/11/2026, status "Aberta"
# - Arquivos: "comprovante_novembro.pdf" e "comprovante_novembro_v2.png"
# - Data atual considerada no teste: 09/11/2026 (fictícia)
#
# Resultado esperado:
# - Após anexar: comprovante "Em análise"; parcela continua "Aberta".
# - Após substituir: novo arquivo, nome e observações; status "Em análise".
# - Após remover: comprovante não aparece na listagem (remoção lógica);
#   parcela continua "Aberta".
# - Comprovante "Aprovado" ou "Rejeitado": nunca é alterado nem removido
#   pelo cooperado.