from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import re
from utils.validabi import validar_bi_angolano

# Create your models here.

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='usuário')
    idade = models.PositiveIntegerField()
    data_nascimento = models.DateField(null=True, blank=True)
    
    # CORRIGIDO: Removido o widget daqui (o widget vai para o Forms/Admin, não no Model)
    bi = models.CharField(
        max_length=14,
        unique=True,
        null=True,
        blank=True,
        validators=[validar_bi_angolano],
        help_text="Ex: 006151112LA041"
    )
    
    endereco = models.CharField(max_length=50)
    numero = models.CharField(max_length=9)
    bairro = models.CharField(max_length=30, blank=True, default='')
    cidade = models.CharField(max_length=30, blank=True, default='')
    provincia = models.CharField(
        max_length=2,
        default='LA',
        choices=(
            ('BO', 'Bengo'),
            ('BG', 'Benguela'),
            ('BI', 'Bié'),
            ('CB', 'Cabinda'),
            ('CC', 'Cuando Cubango'),
            ('CN', 'Cuanza Norte'),
            ('CS', 'Cuanza Sul'),
            ('CU', 'Cunene'),
            ('HU', 'Huambo'),
            ('HI', 'Huíla'),
            ('LA', 'Luanda'),
            ('LS', 'Lunda Sul'),
            ('LN', 'Lunda Norte'),
            ('MA', 'Malanje'),
            ('MO', 'Moxico'),
            ('NE', 'Namibe'),
            ('UE', 'Uíge'),
            ('ZA', 'Zaire'),
        )
    )

    def __str__(self):
        return f'{self.usuario}'

    

    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfis'