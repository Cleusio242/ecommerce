# validators.py
import re
from django.core.exceptions import ValidationError

def validar_bi_angolano(value):
    """
    Valida o formato do Bilhete de Identidade (BI) de Angola.
    Padrão esperado: 9 dígitos + 2 letras maiúsculas + 3 dígitos (Total: 14 caracteres)
    Exemplo: 006151112LA041
    """
    # Remove espaços e converte letras para maiúsculas
    bi = value.strip().upper()
    
    # Expressão regular (Regex) para o formato do BI
    padrao = r'^\d{9}[A-Z]{2}\d{3}$'
    
    if not re.match(padrao, bi):
        raise ValidationError(
            "O número de BI deve conter exatamente 9 dígitos, 2 letras e 3 dígitos finais (Ex: 006151112LA041)."
        )