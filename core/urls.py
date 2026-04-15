from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('signup/', views.signup, name='signup'),
    path('video/<int:video_id>/', views.video_detail,name='video_detail'),
    path('suscripcion/', views.suscripcion, name='suscripcion'),
    path('pagar/', views.pagar, name='pagar'),
    path('pago-exitoso/', views.pago_exitoso, name='pago_exitoso'),
    path('checkout/', views.crear_checkout, name='checkout'),
    path('stripe/webhook/', views.stripe_webhook),

]