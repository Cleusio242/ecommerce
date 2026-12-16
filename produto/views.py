from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views import View
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Q


from . import models
from perfil.models import Perfil
from .models import Mensagem, Produto, Categoria, Banner


def remover_ocultos(request):
    """Tira do carrinho os produtos que deixaram de estar visíveis."""
    carrinho = request.session.get('carrinho')
    if not carrinho:
        return

    visiveis = {
        str(pk) for pk in models.Variacao.objects.filter(
            id__in=list(carrinho), produto__visivel=True
        ).values_list('id', flat=True)
    }
    ocultos = [vid for vid in carrinho if vid not in visiveis]

    if ocultos:
        for vid in ocultos:
            del carrinho[vid]
        request.session.save()
        messages.warning(
            request,
            'Removemos do carrinho produtos que já não estão disponíveis.'
        )


class ListaProdutos(ListView):
    model = models.Produto
    template_name = 'produto/lista.html'
    context_object_name = 'produtos'
    paginate_by = 12
    ordering = ['-id']

    def get_queryset(self):
        qs = super().get_queryset().filter(visivel=True)
        slug = self.request.GET.get('categoria')
        if slug:
            qs = qs.filter(categoria__slug=slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        slug = self.request.GET.get('categoria')
        if slug:
            ctx['categoria_atual'] = Categoria.objects.filter(slug=slug).first()   
        return ctx    



class Busca(ListaProdutos):
    def get_queryset(self, *args, **kwargs):
        termo = self.request.GET.get('termo') or self.request.session.get('termo')
        
        qs = super().get_queryset(*args, **kwargs)

        if not termo:
            return qs

        self.request.session['termo'] = termo

        qs = qs.filter(
            Q(nome__icontains=termo) |
            Q(descricao_curta__icontains=termo) |
            Q(descricao_longa__icontains=termo) |
            Q(categoria__nome__icontains=termo)
        )

        self.request.session.save()
        return qs


class DetalheProduto(DetailView):
    model = models.Produto
    queryset = models.Produto.objects.filter(visivel=True)
    template_name = 'produto/detalhe.html'
    context_object_name = 'produto'
    slug_url_kwarg = 'slug'


class AdicionarAoCarrinho(View):
    def get(self, *args, **kwargs):
        http_referer = self.request.META.get(
            'HTTP_REFERER',
            reverse('produto:lista')
        )
        variacao_id = self.request.GET.get('vid')

        if not variacao_id:
            messages.error(
                self.request,
                'Produto não existe'
            )
            return redirect(http_referer)

        variacao = get_object_or_404(models.Variacao, id=variacao_id)
        variacao_estoque = variacao.estoque
        produto = variacao.produto

        if not produto.visivel:
            messages.error(
                self.request,
                'Produto indisponível'
            )
            return redirect('produto:lista')

        produto_id = produto.id
        produto_nome = produto.nome
        variacao_nome = variacao.nome or ''
        preco_unitario = variacao.preco
        preco_unitario_promocional = variacao.preco_promocional
        quantidade = 1
        slug = produto.slug
        imagem = produto.imagem

        if imagem:
            imagem = imagem.name
        else:
            imagem = ''

        if variacao.estoque < 1:
            messages.error(
                self.request,
                'Estoque insuficiente'
            )
            return redirect(http_referer)

        if not self.request.session.get('carrinho'):
            self.request.session['carrinho'] = {}
            self.request.session.save()

        carrinho = self.request.session['carrinho']

        if variacao_id in carrinho:
            quantidade_carrinho = carrinho[variacao_id]['quantidade']
            quantidade_carrinho += 1

            if variacao_estoque < quantidade_carrinho:
                messages.warning(
                    self.request,
                    f'Estoque insuficiente para {quantidade_carrinho}x no '
                    f'produto "{produto_nome}". Adicionamos {variacao_estoque}x '
                    f'no seu carrinho.'
                )
                quantidade_carrinho = variacao_estoque

            carrinho[variacao_id]['quantidade'] = quantidade_carrinho
            carrinho[variacao_id]['preco_quantitativo'] = preco_unitario * \
                quantidade_carrinho
            carrinho[variacao_id]['preco_quantitativo_promocional'] = preco_unitario_promocional * \
                quantidade_carrinho
        else:
            carrinho[variacao_id] = {
                'produto_id': produto_id,
                'produto_nome': produto_nome,
                'variacao_nome': variacao_nome,
                'variacao_id': variacao_id,
                'preco_unitario': preco_unitario,
                'preco_unitario_promocional': preco_unitario_promocional,
                'preco_quantitativo': preco_unitario,
                'preco_quantitativo_promocional': preco_unitario_promocional,
                'quantidade': 1,
                'slug': slug,
                'imagem': imagem,
            }

        self.request.session.save()

        messages.success(
            self.request,
            f'Produto {produto_nome} {variacao_nome} adicionado ao seu '
            f'carrinho {carrinho[variacao_id]["quantidade"]}x.'
        )

        return redirect(http_referer)


class RemoverDoCarrinho(View):
    def get(self, *args, **kwargs):
        http_referer = self.request.META.get(
            'HTTP_REFERER',
            reverse('produto:lista')
        )
        variacao_id = self.request.GET.get('vid')

        if not variacao_id:
            return redirect(http_referer)

        if not self.request.session.get('carrinho'):
            return redirect(http_referer)

        if variacao_id not in self.request.session['carrinho']:
            return redirect(http_referer)

        carrinho = self.request.session['carrinho'][variacao_id]

        messages.success(
            self.request,
            f'Produto {carrinho["produto_nome"]} {carrinho["variacao_nome"]} '
            f'removido do seu carrinho.'
        )

        del self.request.session['carrinho'][variacao_id]
        self.request.session.save()
        return redirect(http_referer)


class DiminuirDoCarrinho(View):
    def get(self, *args, **kwargs):
        http_referer = self.request.META.get(
            'HTTP_REFERER',
            reverse('produto:lista')
        )
        variacao_id = self.request.GET.get('vid')
        carrinho = self.request.session.get('carrinho')

        if not variacao_id or not carrinho or variacao_id not in carrinho:
            return redirect(http_referer)

        item = carrinho[variacao_id]

        if item['quantidade'] > 1:
            item['quantidade'] -= 1
            item['preco_quantitativo'] = item['preco_unitario'] * item['quantidade']
            item['preco_quantitativo_promocional'] = (
                item['preco_unitario_promocional'] * item['quantidade']
            )
        else:
            # Se estava com 1 unidade, o "−" remove o item
            del carrinho[variacao_id]

        self.request.session.save()
        return redirect(http_referer)




class Carrinho(View):
    def get(self, *args, **kwargs):
        remover_ocultos(self.request)

        contexto = {
            'carrinho': self.request.session.get('carrinho', {})
        }

        return render(self.request, 'produto/carrinho.html', contexto)


class ResumoDaCompra(View):
    def get(self, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return redirect('perfil:criar')

        perfil = Perfil.objects.filter(usuario=self.request.user).exists()

        if not perfil:
            messages.error(
                self.request,
                'Usuário sem perfil.'
            )
            return redirect('perfil:criar')

        remover_ocultos(self.request)

        if not self.request.session.get('carrinho'):
            messages.error(
                self.request,
                'Carrinho vazio.'
            )
            return redirect('produto:lista')

        contexto = {
            'usuario': self.request.user,
            'carrinho': self.request.session['carrinho'],
        }

        return render(self.request, 'produto/resumodacompra.html', contexto)


def faleconosco(request):
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        email = request.POST.get('email', '').strip()
        telefone = request.POST.get('telefone', '').strip()
        assunto = request.POST.get('assunto', '').strip()
        texto = request.POST.get('mensagem', '').strip()

        if nome and email and assunto and len(texto) >= 10:
            Mensagem.objects.create(
                nome=nome,
                email=email,
                telefone=telefone,
                assunto=assunto,
                mensagem=texto,
            )
            messages.success(
                request, 'Mensagem enviada com sucesso! Entraremos em contacto em breve.'
            )
            return redirect('produto:faleconosco_url')

        messages.error(request, 'Preencha todos os campos obrigatórios.')

    return render(request, 'produto/faleconosco.html')


class Home(ListView):
    model = Produto
    queryset = Produto.objects.filter(visivel=True)
    template_name = 'produto/home.html'
    context_object_name = 'produtos'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        produtos = Produto.objects.filter(visivel=True)

        ctx['destaques'] = produtos.order_by('-id')[:3]
        ctx['promocoes'] = produtos.filter(preco_marketing_promocional__gt=0)[:4]
        ctx['novidades'] = produtos.order_by('-id')[:8]
        ctx['categorias'] = Categoria.objects.all()[:6]
        ctx['banners'] = Banner.objects.filter(ativo=True)
        return ctx


def sobrenos(request):
    # Aqui você também pode buscar dados do banco de dados para mandar para o template se quiser
    return render(request, 'produto/sobrenos.html')

def politicadeprivacidade(request):
    return render(request, 'produto/politicadeprivacidade.html')

def termoscondicoes(request):
    return render(request, 'produto/termoscondicoes.html')

def trocasdevolucoes(request):
    return render(request, 'produto/trocasdevolucoes.html')
