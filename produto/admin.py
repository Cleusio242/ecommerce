from django.contrib import admin
from . import models
from .models import ConfigurasaoLoja
from .models import Mensagem, Categoria, Banner

# Register your models here.

class VariacaoInline(admin.TabularInline):
    model = models.Variacao
    extra = 1

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'slug']
    prepopulated_fields = {'slug': ('nome',)}


class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'descricao_curta', 'get_preco_formatado',
                    'get_preco_promocional_formatado', 'visivel']
    list_editable = ['visivel']
    list_filter = ['visivel']

    inlines = [
        VariacaoInline
    ]

admin.site.register(models.Produto, ProdutoAdmin)
admin.site.register(models.Variacao)




@admin.register(ConfigurasaoLoja)
class ConfigurasaoLojaAdmin(admin.ModelAdmin):
    list_display = ('nome_loja', 'favicon')


@admin.register(Mensagem)
class MensagemAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'assunto', 'criada_em', 'lida')
    list_filter = ('lida', 'assunto', 'criada_em')
    search_fields = ('nome', 'email', 'mensagem')
    list_editable = ('lida',)
    readonly_fields = ('nome', 'email', 'telefone', 'assunto', 'mensagem', 'criada_em')
    date_hierarchy = 'criada_em'

    def has_add_permission(self, request):
        return False  # mensagens só chegam pelo site


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'ativo', 'ordem', 'intervalo')
    list_editable = ('ativo', 'ordem')
    list_filter = ('ativo',)    