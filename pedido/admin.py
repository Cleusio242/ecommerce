from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html

from . import models
from .fatura import gerar_fatura


class ItemPedidoInline(admin.TabularInline):
    model = models.ItemPedido
    extra = 0


@admin.register(models.Pedido)
class PedidoAdmin(admin.ModelAdmin):
    inlines = [ItemPedidoInline]
    list_display = (
        'id', 'usuario', 'email', 'provincia', 'total', 'status',
        'link_fatura',
    )
    list_filter = ('status', 'provincia')
    search_fields = ('usuario__username', 'email', 'endereco', 'numero')
    readonly_fields = ('link_fatura',)
    fieldsets = (
        ('Cliente', {
            'fields': (
                'usuario', 'email', 'endereco', 'numero', 'provincia',
            )
        }),
        ('Pedido', {
            'fields': ('total', 'qtd_total', 'status', 'link_fatura')
        }),
    )

    @admin.display(description='Fatura')
    def link_fatura(self, obj):
        if not obj or not obj.pk:
            return '-'
        url = reverse('admin:pedido_pedido_fatura', args=[obj.pk])
        return format_html('<a href="{}">Baixar PDF</a>', url)

    def get_urls(self):
        urls = [
            path(
                '<int:pk>/fatura/',
                self.admin_site.admin_view(self.fatura_view),
                name='pedido_pedido_fatura',
            ),
        ]
        return urls + super().get_urls()

    def fatura_view(self, request, pk):
        pedido = get_object_or_404(models.Pedido, pk=pk)
        if not self.has_view_permission(request, pedido):
            raise PermissionDenied
        return gerar_fatura(pedido)


admin.site.register(models.ItemPedido)
