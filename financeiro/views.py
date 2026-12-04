
import json
from pathlib import Path
import uuid

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone

BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = BASE_DIR / "dados" / "comprovantes.json"


# Lê os dados armazenados no arquivo JSON.
def carregar_dados():
    if not ARQUIVO_DADOS.exists():
        return {"contas": [], "comprovantes": []}

    with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# Salva os dados no arquivo JSON.
def salvar_dados(dados):
    ARQUIVO_DADOS.parent.mkdir(parents=True, exist_ok=True)

    temporario = ARQUIVO_DADOS.with_suffix(".tmp")

    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)

    temporario.replace(ARQUIVO_DADOS)


# Localiza uma parcela dentro das contas.
def buscar_parcela_nos_dados(dados, id_parcela):
    for conta in dados["contas"]:
        for parcela in conta.get("parcelas", []):
            if parcela["id"] == id_parcela:
                return conta, parcela

    return None, None


# Localiza um comprovante que ainda não foi removido.
def buscar_comprovante(dados, id_comprovante):
    return next(
        (
            item for item in dados["comprovantes"]
            if item["id"] == id_comprovante
            and not item.get("removido", False)
        ),
        None,
    )


# Redireciona a página inicial para a listagem de contas.
def dashboard(request):
    return redirect("contas")


# Exibe as contas, parcelas e comprovantes.
def contas(request):
    dados = carregar_dados()

    return render(
        request,
        "financeiro/contas.html",
        {
            "contas": dados["contas"],
            "comprovantes": dados["comprovantes"],
        },
    )


# Exibe o formulário de anexar ou editar.
def _formulario(request, parcela, comprovante=None, erro=None):
    return render(
        request,
        "financeiro/anexar_comprovante.html",
        {
            "parcela": parcela,
            "comprovante": comprovante,
            "erro": erro,
        },
    )


# Salva o arquivo enviado pelo usuário.
def _salvar_upload(upload):
    nome_seguro = Path(upload.name).name
    nome_armazenado = f"{uuid.uuid4().hex}_{nome_seguro}"

    pasta = settings.MEDIA_ROOT / "comprovantes"
    pasta.mkdir(parents=True, exist_ok=True)

    destino = pasta / nome_armazenado

    with open(destino, "wb+") as arquivo_destino:
        for bloco in upload.chunks():
            arquivo_destino.write(bloco)

    return nome_armazenado


# ANEXAR COMPROVANTE
def anexar_comprovante(request, id_parcela):
    dados = carregar_dados()

    _, parcela = buscar_parcela_nos_dados(dados, id_parcela)

    if parcela is None:
        messages.error(request, "Parcela não encontrada.")
        return redirect("contas")

    if request.method == "POST":
        upload = request.FILES.get("arquivo")
        nome = request.POST.get("nome_arquivo", "").strip()
        observacoes = request.POST.get("observacoes", "").strip()

        # RN1: arquivo e nome são obrigatórios.
        if not upload or not nome:
            return _formulario(
                request,
                parcela,
                erro="Arquivo e nome são obrigatórios."
            )

        # Não permite anexar em parcela paga ou removida.
        if parcela.get("status") == "Paga" or parcela.get("removida", False):
            return _formulario(
                request,
                parcela,
                erro="Não é permitido anexar comprovante a esta parcela."
            )

        # RN4: somente um comprovante em análise por parcela.
        pendente = any(
            item["id_parcela"] == id_parcela
            and item.get("status") == "Em análise"
            and not item.get("removido", False)
            for item in dados["comprovantes"]
        )

        if pendente:
            return _formulario(
                request,
                parcela,
                erro="Já existe um comprovante em análise para esta parcela."
            )

        nome_armazenado = _salvar_upload(upload)

        proximo_id = max(
            (item["id"] for item in dados["comprovantes"]),
            default=0
        ) + 1

        dados["comprovantes"].append({
            "id": proximo_id,
            "id_parcela": id_parcela,
            "arquivo": nome_armazenado,
            "nome": nome,
            "observacoes": observacoes,
            "status": "Em análise",
            "data_envio": timezone.localdate().strftime("%d/%m/%Y"),
            "removido": False,
        })

        salvar_dados(dados)

        messages.success(request, "Comprovante enviado com sucesso.")

        return redirect("contas")

    return _formulario(request, parcela)


# EDITAR COMPROVANTE
def editar_comprovante(request, id_comprovante):
    dados = carregar_dados()

    comprovante = buscar_comprovante(dados, id_comprovante)

    if comprovante is None:
        messages.error(request, "Comprovante não encontrado.")
        return redirect("contas")

    _, parcela = buscar_parcela_nos_dados(
        dados,
        comprovante["id_parcela"]
    )

    # RN5: somente comprovantes em análise podem ser editados.
    if (
        comprovante.get("status") != "Em análise"
        or parcela is None
        or parcela.get("status") == "Paga"
    ):
        messages.error(request, "Este comprovante não pode ser alterado.")
        return redirect("contas")

    if request.method == "POST":
        upload = request.FILES.get("arquivo")
        nome = request.POST.get("nome_arquivo", "").strip()
        observacoes = request.POST.get("observacoes", "").strip()

        if not nome or (not upload and not comprovante.get("arquivo")):
            return _formulario(
                request,
                parcela,
                comprovante,
                "Arquivo e nome são obrigatórios."
            )

        if upload:
            comprovante["arquivo"] = _salvar_upload(upload)

        comprovante["nome"] = nome
        comprovante["observacoes"] = observacoes

        salvar_dados(dados)

        messages.success(request, "Comprovante atualizado com sucesso.")

        return redirect("contas")

    return _formulario(request, parcela, comprovante)


# REMOVER COMPROVANTE
def remover_comprovante(request, id_comprovante):
    dados = carregar_dados()

    comprovante = buscar_comprovante(dados, id_comprovante)

    if comprovante is None:
        messages.error(request, "Comprovante não encontrado.")
        return redirect("contas")

    _, parcela = buscar_parcela_nos_dados(
        dados,
        comprovante["id_parcela"]
    )

    # RN6 e RN8: impede remover comprovante não permitido.
    permitido = (
        comprovante.get("status") == "Em análise"
        and parcela is not None
        and parcela.get("status") != "Paga"
    )

    if not permitido:
        messages.error(request, "Este comprovante não pode ser removido.")
        return redirect("contas")

    if request.method == "POST":
        # Remoção lógica: o registro continua no JSON.
        comprovante["removido"] = True
        comprovante["data_remocao"] = timezone.now().isoformat()

        salvar_dados(dados)

        messages.success(request, "Comprovante removido com sucesso.")

        return redirect("contas")

    return render(
        request,
        "financeiro/confirmar_remocao.html",
        {"comprovante": comprovante},
    )


# VISUALIZAR COMPROVANTE
def visualizar_comprovante(request, id_comprovante):
    dados = carregar_dados()

    comprovante = buscar_comprovante(dados, id_comprovante)

    if comprovante is None:
        messages.error(request, "Comprovante não encontrado.")
        return redirect("contas")

    return render(
        request,
        "financeiro/visualizar_comprovante.html",
        {
            "comprovante": comprovante,
            "url_arquivo": (
                settings.MEDIA_URL
                + "comprovantes/"
                + comprovante["arquivo"]
            ),
        },
    )


# Página temporária usada para verificar a leitura do JSON.
def teste_leitura_dados(request):
    return render(
        request,
        "financeiro/teste_dados.html",
        {"dados": carregar_dados()}
    )
