## Mini Projeto: Especificação de Cenários de Teste - BVapp
Este repositório contém a documentação e organização de cenários de teste referentes aos requisitos funcionais do módulo financeiro no projeto BVapp.

## Comandos para rodar os testes
#### Subir o servidor local Django 
    uv run python manage.py runserver

Esse comando instala as dependências de desenvolvimento declaradas no projeto, incluindo o Pytest e o Faker.
    
    uv sync --group dev

Esse comando não executa os testes. Ele apenas verifica quais testes o Pytest encontrou.
    
    uv run pytest --collect-only -v
#### Rodar o teste
    uv run pytest functional_tests/nome_teste.py -v -s
-v: mostra o nome de cada teste.
-s: permite visualizar mensagens impressas no terminal.

#### Rodar todos os testes
    uv run pytest -v

#### Caso de problema na porta
    uv run python manage.py runserver 8001
mudar também no http no teste
