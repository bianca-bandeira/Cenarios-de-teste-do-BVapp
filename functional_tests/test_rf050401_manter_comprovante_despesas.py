'''
UC002 - Manter comprovante de despesa da cooperativa (anexar, consultar, substituir e remover)

Objetivo: Permitir que o tesoureiro anexe, consulte, substitua e remova os
comprovantes das despesas da cooperativa (contas a pagar), como um fluxo
completo.

Requisitos:
- RF050401

Ator:
- Tesoureiro

Autor: Bianca Rodrigues Bandeira
'''

# 🟢 [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------

# Pré-condição: o  tesoureiro está autenticado e existe a conta a pagar "Conta de energia da sede", 
# com a parcela 1 não removida nem cancelada. 
# O pagamento da despesa foi realizado fora da plataforma.

# 1 - O ator acessa a página de contas a pagar, localiza a 
# conta "Conta de energia da sede" e seleciona a parcela 1.

# 2 - O sistema exibe os dados da parcela e as opções disponíveis, incluindo a opção de anexar comprovante.

# 3 - O ator seleciona a opção de anexar comprovante.

# 4 - O sistema exibe o formulário com os campos:
    # - Parcela (já identificada)
    # - Arquivo (obrigatório)
    # - Nome do arquivo (obrigatório)
    # - Observações (opcional)
    # - Opção "Salvar"

# 5 - O ator seleciona o arquivo "fatura_energia.pdf", informa o nome "Fatura de
# energia - novembro" e a observação "Pago via boleto" e seleciona "Salvar". [A4] [A5]

# 6 - O sistema valida os dados e registra o comprovante com o status
# "Aprovado", sem passar por análise. [RN2]

# 7 - O sistema registra o comprovante como sustentação do pagamento. [RN3]

# 8 - O sistema atualiza a parcela com o status "Paga" e exibe uma mensagem de
# sucesso.

# ---------------------------------------------------------------
# 🟠 [A1] - CONSULTAR 

# 1 - O ator acessa a página de contas a pagar.

# 2 - O sistema exibe a listagem das contas a pagar da cooperativa, 
# apresentando suas respectivas parcelas e os comprovantes associados a cada parcela, quando existirem.

# 3 - O ator localiza a conta "Conta de energia da sede" e 
# identifica a parcela 1 e o comprovante "Fatura de energia - novembro".

# 4 - O sistema apresenta os dados do comprovante, incluindo o nome, a data de envio e o status "Aprovado".

# 5 - O ator seleciona o comprovante para visualizá-lo.

# 6 - O sistema exibe o arquivo "fatura_energia.pdf".

# ---------------------------------------------------------------
# 🟠 [A2] - SUBSTITUIR
# 1 - O ator executa o [A1] e escolhe a opção de substituir.

# 2 - O sistema exibe o formulário preenchido com os dados atuais do comprovante.

# 3 - O ator troca o arquivo por "fatura_energia_v2.pdf" e altera o nome e as
# observações e seleciona "Salvar".

# 4 - O sistema valida e salva as alterações no comprovante.

# 5 - O ator consulta o comprovante e verifica os novos dados.

# ---------------------------------------------------------------
# 🟠 [A3] - REMOVER
# 1 - O ator executa o [A1] e solicita a remoção do comprovante que sustenta o pagamento da
# despesa.

# 2 - O sistema pede a confirmação da remoção.

# 3 - O ator confirma.

# 4 - O sistema remove logicamente o comprovante. [RN4]

# 5 - O ator acessa a listagem e verifica que o comprovante não aparece.

# ---------------------------------------------------------------
# 🟠 [A4] - PARCELA REMOVIDA OU CANCELADA

# 1 - O ator tenta anexar um comprovante a uma parcela de conta a pagar removida
# e depois a uma cancelada.

# 2 - O sistema não permite o envio nos dois casos. [RN1]


# ---------------------------------------------------------------
# 🟠 [A5] - ARQUIVO INVÁLIDO

# 1 - O ator tenta enviar sem arquivo, sem nome, com formato .docx e com um
# arquivo de 6 MB.

# 2 - O sistema rejeita cada tentativa com mensagem de erro e não registra o
# comprovante. [RN5]


# ---------------------------------------------------------------
# 🟠 [A6] - ANEXAR SEM OBSERVAÇÕES

# 1 - O ator deixa as observações vazias.

# 2 - O sistema registra o comprovante normalmente. [RN5]


# ---------------------------------------------------------------
# 🟠 [A7] - COMPROVANTE DO TESOUREIRO NÃO ENTRA NA FILA DE VALIDAÇÃO

# 1 - O ator executa o [FP]

# 2 - O ator acessa a página de comprovantes e verifica a fila de comprovantes pendentes de validação.

# 3 - O sistema não exibe o comprovante da despesa, pois ele nasce "Aprovado" e
# não há segunda análise. [RN2]


# ---------------------------------------------------------------
# 🟣 [RN1] ESCOPO DO TESOUREIRO

# O tesoureiro só anexa comprovantes a parcelas não
# removidas nem canceladas.

# ---------------------------------------------------------------
# 🟣 [RN2] STATUS INICIAL

# O comprovante anexado pelo tesoureiro nasce "Aprovado".

# ---------------------------------------------------------------
# 🟣 [RN3] SUSTENTAÇÃO DO PAGAMENTO

# O comprovante sustenta o registro de pagamento da despesa.

# ---------------------------------------------------------------
# 🟣 [RN4] REMOÇÃO LÓGICA

# A remoção é lógica e o comprovante deixa de aparecer nas listagens.

# ---------------------------------------------------------------
# 🟣 [RN5] VALIDAÇÃO DO ARQUIVO

# Arquivo e nome são obrigatórios; formatos PDF, JPEG, JPG e PNG; tamanho
# máximo parametrizado (padrão 5 MB); observações opcionais.


# [DADOS] DADOS E RESULTADOS ESPERADOS
# ---------------------------------------------------------------

# Dados de teste:
# - Conta a pagar "Conta de energia da sede", parcela 1, R$ 800,00
# - Arquivos: "fatura_energia.pdf" e "fatura_energia_v2.pdf"
#
# Resultado esperado:
# - Após anexar: comprovante "Aprovado", com parcela e data de envio "10/11/2026".
# - Após substituir: novos dados exibidos.
# - Após o estorno: comprovante removido logicamente e fora das listagens.