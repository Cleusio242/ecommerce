from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from . import views

app_name = 'perfil'
urlpatterns = [
    path('', views.Criar.as_view(), name="criar"),
    path('atualizar/', views.Atualizar.as_view(), name="atualizar"),
    path('login/', views.Login.as_view(), name="login"),
    path('logout/', views.Logout.as_view(), name="logout"),

    # Recuperação de senha
    path('senha/recuperar/',
         auth_views.PasswordResetView.as_view(
             template_name='perfil/senha/recuperar.html',
             email_template_name='perfil/senha/email.txt',
             subject_template_name='perfil/senha/assunto.txt',
             success_url=reverse_lazy('perfil:password_reset_done'),
         ),
         name='password_reset'),

    path('senha/recuperar/enviado/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='perfil/senha/enviado.html',
         ),
         name='password_reset_done'),

    path('senha/redefinir/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='perfil/senha/redefinir.html',
             success_url=reverse_lazy('perfil:password_reset_complete'),
         ),
         name='password_reset_confirm'),

    path('senha/concluida/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='perfil/senha/concluida.html',
         ),
         name='password_reset_complete'),
]