from django.urls import path
from . import views

app_name = 'produto'

urlpatterns = [
    # 1. Rota raiz
    path('', views.Home.as_view(), name='home_url'),
    path('lista/', views.ListaProdutos.as_view(), name="lista"),

    # 2. Rotas fixas (específicas)
    path('adicionaraocarrinho/', views.AdicionarAoCarrinho.as_view(),
         name="adicionaraocarrinho"),
    path('removerdocarrinho/', views.RemoverDoCarrinho.as_view(),
         name="removerdocarrinho"),

    path('diminuirdocarrinho/', views.DiminuirDoCarrinho.as_view(), name='diminuirdocarrinho'),  
       
    path('carrinho/', views.Carrinho.as_view(), name="carrinho"),
    path('resumodacompra/', views.ResumoDaCompra.as_view(),
         name="resumodacompra"),
    path('busca/', views.Busca.as_view(), name="busca"),
    path('sobrenos/', views.sobrenos, name='sobrenos_url'),
    path('faleconosco/', views.faleconosco, name='faleconosco_url'),
    path('politicadeprivacidade/', views.politicadeprivacidade, name='politicadeprivacidade_url'),
    path('termoscondicoes/', views.termoscondicoes, name='termoscondicoes_url'), 
    path('trocasdevolucoes/', views.trocasdevolucoes, name='trocasdevolucoes_url'),

    # 3. Rota genérica por último
    path('<slug>', views.DetalheProduto.as_view(), name="detalhe"),
]