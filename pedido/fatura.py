from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa


def formata_kz(valor):
    texto = f'{valor:,.2f}'
    texto = texto.replace(',', 'X').replace('.', ',').replace('X', '.')
    return f'{texto} Kz'


def gerar_fatura(pedido):
    itens = []
    for item in pedido.itempedido_set.all():
        # preco e preco_promocional guardam o total da linha
        total = item.preco_promocional or item.preco
        unitario = total / item.quantidade if item.quantidade else 0
        itens.append({
            'produto': item.produto,
            'variacao': item.variacao,
            'quantidade': item.quantidade,
            'unitario': formata_kz(unitario),
            'total': formata_kz(total),
        })

    html = render_to_string('pedido/fatura_pdf.html', {
        'pedido': pedido,
        'cliente': pedido.usuario.get_full_name() or pedido.usuario.username,
        'itens': itens,
        'total': formata_kz(pedido.total),
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="fatura-{pedido.pk}.pdf"'
    )

    resultado = pisa.CreatePDF(html, dest=response, encoding='UTF-8')
    if resultado.err:
        return HttpResponse('Erro ao gerar o PDF.', status=500)

    return response
