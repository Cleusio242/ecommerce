from django.conf import settings
import os
from PIL import Image
from django.db import models
from django.utils.text import slugify
from utils import utils





class Categoria(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    imagem = models.ImageField(upload_to='categorias/%Y/%m/', blank=True, null=True)

    class Meta:
        ordering = ['nome']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome





class Produto(models.Model):
    nome = models.CharField(max_length=255)
    descricao_curta = models.TextField(max_length=255)
    descricao_longa = models.TextField()
    imagem = models.ImageField(
        upload_to='produto_imagens/%Y/%m/', blank=True, null=True)
    slug = models.SlugField(unique=True, blank=True, null=True)
    preco_marketing = models.FloatField(verbose_name='Preço')
    preco_marketing_promocional = models.FloatField(
        default=0, blank=True, verbose_name='Preço Promo.')

    categoria = models.ForeignKey(
    Categoria, on_delete=models.SET_NULL,
    null=True, blank=True, related_name='produtos'
    )
       
    tipo = models.CharField(
        default='V',
        max_length=1,
        choices=(
            ('V', 'Variável'),
            ('S', 'Simples'),
        )
    )

    visivel = models.BooleanField('Visível', default=True)

    def get_preco_formatado(self):
        return utils.formata_preco(self.preco_marketing)
    get_preco_formatado.short_description = 'Preço'

    def get_preco_promocional_formatado(self):
        return utils.formata_preco(self.preco_marketing_promocional)
    get_preco_promocional_formatado.short_description = 'Preço Promo.'

    @staticmethod
    def resize_image(img, new_width=800):
        img_full_path = os.path.join(settings.MEDIA_ROOT, img.name)
        img_pil = Image.open(img_full_path)
        original_width, original_height = img_pil.size

        if original_width <= new_width:
            img_pil.close()
            return

        new_height = round((new_width * original_height) / original_width)

        new_img = img_pil.resize((new_width, new_height), Image.LANCZOS)
        new_img.save(
            img_full_path,
            optimize=True,
            quality=50
        )

    def save(self, *args, **kwargs):
        if self.preco_marketing_promocional is None:
            self.preco_marketing_promocional = 0

        if not self.slug:
            self.slug = slugify(self.nome)

        super().save(*args, **kwargs)

        if self.imagem:
            self.resize_image(self.imagem, 800)

    def __str__(self):
        return self.nome






class Variacao(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    nome = models.CharField(max_length=50, blank=True, null=True)
    preco = models.FloatField()
    preco_promocional = models.FloatField(default=0, blank=True)
    estoque = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.nome or self.produto.nome

    class Meta:
        verbose_name = 'Variação'
        verbose_name_plural = 'Variações'





class ConfigurasaoLoja(models.Model):
    nome_loja = models.CharField(max_length=100, default="Minha Loja")
    favicon = models.ImageField(upload_to='favicons/', blank=True, null=True)

    class Meta:
        verbose_name = "Configuração da Loja"
        verbose_name_plural = "Configurações da Loja"

    def __str__(self):
        return self.nome_loja        




class Mensagem(models.Model):
    ASSUNTOS = [
        ('Dúvida sobre uma encomenda', 'Dúvida sobre uma encomenda'),
        ('Informação sobre um produto', 'Informação sobre um produto'),
        ('Troca ou devolução', 'Troca ou devolução'),
        ('Pagamento', 'Pagamento'),
        ('Sugestão ou reclamação', 'Sugestão ou reclamação'),
        ('Outro', 'Outro'),
    ]

    nome = models.CharField(max_length=120)
    email = models.EmailField()
    telefone = models.CharField(max_length=30, blank=True)
    assunto = models.CharField(max_length=60, choices=ASSUNTOS)
    mensagem = models.TextField()
    criada_em = models.DateTimeField(auto_now_add=True)
    lida = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Mensagem'
        verbose_name_plural = 'Mensagens'
        ordering = ['-criada_em']

    def __str__(self):
        return f'{self.nome} - {self.assunto}'    



class Banner(models.Model):
    titulo = models.CharField('Título', max_length=100, blank=True)
    descricao = models.CharField('Descrição', max_length=200, blank=True)
    imagem = models.ImageField('Imagem', upload_to='banners/%Y/%m/')
    link = models.URLField('Link (opcional)', blank=True)
    ativo = models.BooleanField('Ativo', default=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)
    intervalo = models.PositiveIntegerField(
        'Intervalo (ms)', default=5000,
        help_text='Tempo de exibição em milissegundos. Ex.: 5000 = 5 segundos.'
    )

    class Meta:
        verbose_name = 'Banner'
        verbose_name_plural = 'Banners'
        ordering = ['ordem', 'id']

    def __str__(self):
        return self.titulo or f'Banner {self.pk}'
    