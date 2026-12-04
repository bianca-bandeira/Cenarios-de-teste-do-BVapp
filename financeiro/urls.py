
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
]
