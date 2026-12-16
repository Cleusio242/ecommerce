from django.db import models
from django.contrib.auth.models import User


PROVINCIAS = [
    (nome, nome) for nome in (
        'Bengo', 'Benguela', 'Bié', 'Cabinda', 'Cuando', 'Cuanza Norte',
        'Cuanza Sul', 'Cubango', 'Cunene', 'Huambo', 'Huíla',
        'Icolo e Bengo', 'Luanda', 'Lunda Norte', 'Lunda Sul', 'Malanje',
        'Moxico', 'Moxico Leste', 'Namibe', 'Uíge', 'Zaire',
    )
]


class Pedido(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField('E-mail', blank=True)
    endereco = models.CharField('Endereço', max_length=255, blank=True)
    numero = models.CharField('Número', max_length=30, blank=True)
    provincia = models.CharField(
        'Província', max_length=30, blank=True, choices=PROVINCIAS
    )
    total = models.FloatField()
    qtd_total = models.PositiveIntegerField(default=0)
    status = models.CharField(
        default="C",
        max_length=1,
        choices=(
            ('A', 'Aprovado'),
            ('C', 'Criado'),
            ('R', 'Reprovado'),
            ('P', 'Pendente'),
            ('E', 'Enviado'),
            ('F', 'Finalizado'),
        )
    )

    def save(self, *args, **kwargs):
        # Se o e-mail estiver vazio, usa o e-mail da conta do cliente
        if not self.email and self.usuario_id:
            self.email = self.usuario.email
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Pedido N. {self.pk}'


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    produto = models.CharField(max_length=255)
    produto_id = models.PositiveIntegerField()
    variacao = models.CharField(max_length=255)
    variacao_id = models.PositiveIntegerField()
    preco = models.FloatField()
    preco_promocional = models.FloatField(default=0)
    quantidade = models.PositiveIntegerField()
    imagem = models.CharField(max_length=2000)

    def __str__(self):
        return f'Item do {self.pedido}'

    class Meta:
        verbose_name = 'Item do pedido'
        verbose_name_plural = 'Itens do pedido'
