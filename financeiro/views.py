from django.shortcuts import render


def dashboard(request):
    """Tela demonstrativa do módulo financeiro, com dados locais no front-end."""
    return render(request, 'financeiro/dashboard.html')
