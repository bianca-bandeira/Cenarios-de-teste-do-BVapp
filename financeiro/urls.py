
from django.urls import path
from . import views

urlpatterns = [
    path("", views.contas, name="inicio"),

    path("contas/", views.contas, name="contas"),

    path(
        "teste-dados/",
        views.teste_leitura_dados,
        name="teste_dados"
    ),

    path(
        "parcelas/<int:id_parcela>/anexar/",
        views.anexar_comprovante,
        name="anexar_comprovante"
    ),

    path(
        "comprovantes/<int:id_comprovante>/editar/",
        views.editar_comprovante,
        name="editar_comprovante"
    ),

    path(
        "comprovantes/<int:id_comprovante>/remover/",
        views.remover_comprovante,
        name="remover_comprovante"
    ),

    path(
        "comprovantes/<int:id_comprovante>/visualizar/",
        views.visualizar_comprovante,
        name="visualizar_comprovante"
    ),
]
