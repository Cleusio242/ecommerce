# type: ignore
# flake8: noqa

#Comando:
SECRET_KEY = 'django-insecure-b=%cac)dpx=pnfc3xiwe1q1b_@wu$erd5zp^x1=(om#a2mz29a'



#DEBUG deve ser false em produção
DEBUG = False

#Seu domínio ou IP podem vir aqui

ALLOWED_HOSTS = ['34.61.184.205']


# Database, configure para postgresql ou mysql em produção

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'loja',
        'USER': 'loja_user',
        'PASSWORD': 'loja_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}