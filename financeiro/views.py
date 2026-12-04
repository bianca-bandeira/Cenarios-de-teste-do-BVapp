from django.shortcuts import render
from django.conf import settings
import json
from pathlib import Path
import uuid


def dashboard(request):
    """Tela demonstrativa do módulo financeiro, com dados locais no front-end."""
    return render(request, 'financeiro/dashboard.html')

# Caminho da pasta principal do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# Caminho do arquivo que guarda os dados
ARQUIVO_DADOS = BASE_DIR / "dados" / "comprovantes.json"


def carregar_dados():
    if not ARQUIVO_DADOS.exists():
        dados = {
            "contas": [],
            "comprovantes": []
        }

        salvar_dados(dados)
        return dados

    with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)

def salvar_dados(dados):
    """
    Salva as alterações no arquivo JSON.
    """

    ARQUIVO_DADOS.parent.mkdir(parents=True, exist_ok=True)

    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as arquivo:
        json.dump(
            dados,
            arquivo,
            ensure_ascii=False,
            indent=4
        )


def buscar_parcela(id_parcela):
    """
    Procura uma parcela pelo seu identificador.
    """

    dados = carregar_dados()

    for conta in dados["contas"]:
        for parcela in conta["parcelas"]:
            if parcela["id"] == id_parcela:
                return parcela

    return None


def listar_comprovantes():
    """
    Retorna todos os comprovantes cadastrados.
    """

    dados = carregar_dados()

    return dados["comprovantes"]

def teste_leitura_dados(request):
    dados = carregar_dados()

    return render(
        request,
        'financeiro/teste_dados.html',
        {'dados': dados}
    )

def anexar_comprovante(request, id_parcela):
    parcela = buscar_parcela(id_parcela)

    if parcela is None:
        return render(
            request,
            'financeiro/anexar_comprovante.html',
            {'erro': 'Parcela não encontrada.'}
        )

    if request.method == 'POST':

        arquivo = request.FILES.get('arquivo')
        nome = request.POST.get('nome', '').strip()
        observacoes = request.POST.get('observacoes', '').strip()

        # Validar campos obrigatórios
        if not arquivo or not nome:
            return render(
                request,
                'financeiro/anexar_comprovante.html',
                {
                    'parcela': parcela,
                    'erro': 'Arquivo e nome são obrigatórios.'
                }
            )

        # Verificar se já existe comprovante em análise
        dados = carregar_dados()

        for comprovante in dados['comprovantes']:
            if (
                comprovante['id_parcela'] == id_parcela
                and comprovante['status'] == 'Em análise'
                and not comprovante.get('removido', False)
            ):
                return render(
                    request,
                    'financeiro/anexar_comprovante.html',
                    {
                        'parcela': parcela,
                        'erro': 'Já existe um comprovante em análise.'
                    }
                )

        # Criar nome único para o arquivo
        nome_arquivo = f"{uuid.uuid4().hex}_{arquivo.name}"

        pasta = settings.MEDIA_ROOT / 'comprovantes'
        pasta.mkdir(parents=True, exist_ok=True)

        caminho = pasta / nome_arquivo

        # Salvar arquivo enviado
        with open(caminho, 'wb+') as destino:
            for parte in arquivo.chunks():
                destino.write(parte)

        # Criar registro do comprovante
        novo_comprovante = {
            'id': len(dados['comprovantes']) + 1,
            'id_parcela': id_parcela,
            'arquivo': nome_arquivo,
            'nome': nome,
            'observacoes': observacoes,
            'status': 'Em análise',
            'removido': False
        }

        dados['comprovantes'].append(novo_comprovante)

        salvar_dados(dados)

        return render(
            request,
            'financeiro/anexar_comprovante.html',
            {
                'parcela': parcela,
                'sucesso': 'Comprovante anexado com sucesso!'
            }
        )

    return render(
        request,
        'financeiro/anexar_comprovante.html',
        {'parcela': parcela}
    )