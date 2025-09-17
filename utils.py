import requests
import pandas as pd


paginas_produto = {
    "extrato_conta": None,
    "menu_navegador": None,
    "acompanhar_proposta": "CDC",
    "proposta_entrada": "CDC",
    "autorizacao_debito": "Credito_PF",
    "confirmacao_jornada": "Credito_PF",
    "detalhes_confirmacao": "Credito_PF",
    "novo_emprestimo": "Credito_PF",
    "opcoes_emprestimo": "Credito_PF",
    "resultado_credito": "Credito_PF",
    "selecao_credito": "Credito_PF",
    "selecao_data_quota": "Credito_PF",
    "selecao_parcelas": "Credito_PF",
    "sobre_cancelamento": "Credito_PF",
    "sobre_pagamento": "Credito_PF",
    "telefones_credito": "Credito_PF",
    "todas_opcoes_quotas": "Credito_PF",
    "central_pagamentos": "Pagamentos",
    "confirmacao_boleto": "Pagamentos",
    "detalhes_pagamento": "Pagamentos",
    "pagamento": "Pagamentos",
    "sucesso_boleto": "Pagamentos",
    "central_pix": "Pix",
    "confirmacao_pix": "Pix",
    "inicial_pix": "Pix",
    "resumo_pix": "Pix",
    "valor_pix": "Pix"
}

funil = [
    {'ordem': 2, 'pagina': 'central_pix', 'produto': 'Pix'},
    {'ordem': 4, 'pagina': 'confirmacao_pix', 'produto': 'Pix'},
    {'ordem': 1, 'pagina': 'inicial_pix', 'produto': 'Pix'},
    {'ordem': 5, 'pagina': 'resumo_pix', 'produto': 'Pix'},
    {'ordem': 3, 'pagina': 'valor_pix', 'produto': 'Pix'}
]


def monta_municipio_regiao():
    url = 'https://servicodados.ibge.gov.br/api/v1/localidades/municipios'
    resposta = requests.get(url)
    municipios = resposta.json()

    minicipio_regiao = {}
    for municipio in municipios:
        if municipio.get('microrregiao'):
            minicipio_regiao[municipio['nome']] = municipio['microrregiao']['mesorregiao']['UF']['regiao']['nome']
    return minicipio_regiao


def categorizar_periodo(hora):
    bins = [
        pd.Timestamp('00:00:00').time(),
        pd.Timestamp('06:00:00').time(),
        pd.Timestamp('12:00:00').time(),
        pd.Timestamp('18:00:00').time(),
        pd.Timestamp('23:59:59').time()
    ]
    labels = ['Madrugada', 'Manhã', 'Tarde', 'Noite']
    for i in range(len(bins)-1):
        if bins[i] <= hora < bins[i + 1]:
            return labels[i]
    return labels[-1]


def identificar_conversao(grupo):
    '''
        Identifica visitas com conversão
        Recebe um grupamento
        Retorna se teve conversão
    '''
    produto_dict = {
        'CDC': ('proposta_entrada', 'acompanhar_proposta'),
        'Credito_PF': ('autorizacao_debito', 'confirmacao_jornada'),
        'Pagamentos': ('confirmacao_boleto', 'sucesso_boleto'),
        'Pix': ('confirmacao_pix', 'resumo_pix')
    }

    for key, value in grupo.groupby(['produto']):
        paginas = value['pagina_acessada'].unique()
        pre_conversao, pos_conversao = produto_dict[key[0]]
        return pre_conversao in paginas and pos_conversao in paginas
