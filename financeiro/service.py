import json
from pathlib import Path


# Caminho da pasta principal do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# Caminho do arquivo que guarda os dados
ARQUIVO_DADOS = BASE_DIR / "dados" / "comprovantes.json"


def carregar_dados():
    """
    Lê os dados das contas, parcelas e comprovantes.
    """

    if not ARQUIVO_DADOS.exists():
        return {
            "contas": [],
            "comprovantes": []
        }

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