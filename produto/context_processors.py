from .models import ConfigurasaoLoja

def configuracao_loja(request):
    # Pega a primeira configuração cadastrada no banco de dados
    config = ConfigurasaoLoja.objects.first()
    return {
        'config_loja': config
    }