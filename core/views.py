
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from .decorators import subscription_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Video,Category


def home(request):
    return render(request, 'home.html')

@login_required
@subscription_required



def dashboard(request):

    categories = Category.objects.all()

    data = []

    for category in categories:

        published_videos = category.videos.filter(is_published=True)

        if published_videos.exists():

            data.append({
                'name': category.name,
                'videos': published_videos
            })

    profile = request.user.profile

    days_left = None
    progress = 0

    real_days = None

    # 🔥 SOLO SI ESTÁ EN GRACIA
    if profile.in_grace_period():

        now = timezone.now().date()

        days_left = (profile.grace_period_end.date() - now.date()).days
        real_days = days_left
        if days_left <= 0:
            days_left = 1

        total = profile.grace_period_end.date() - profile.subscription_end.date()
        real_days = days_left

        total_days = total.days if total.days > 0 else 5

        progress = int((days_left / total_days) * 100)

    return render(
        request,
        'dashboard.html',
        {
            'categories': data,
            'days_left': days_left,
            'progress': progress,
            'grace_end': profile.grace_period_end,
            'real_days': real_days,
        }
    )




def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('/accounts/login/')

    else:
        form = CustomUserCreationForm()

    return render(request, 'signup.html', {'form': form})

from django.shortcuts import get_object_or_404


@login_required
@subscription_required
def video_detail(request, video_id):

    video = get_object_or_404(
        Video,
        id=video_id,
        is_published=True
    )

    return render(
        request,
        'video_detail.html',
        {
            'video': video
        }
    )


@login_required
def suscripcion(request):
    return render(request, 'suscripcion.html')

@login_required
def pagar(request):

    profile = request.user.profile
    profile.is_active_subscription = True




    profile.subscription_start = timezone.now()

    profile.subscription_end = timezone.now() + timedelta(days=30)

    profile.grace_period_end = profile.subscription_end + timedelta(days=5)

    profile.save()


    profile.save()
    messages.success(request, '¡Suscripción activada con éxito!')
    return redirect('pago_exitoso')



@login_required
def pago_exitoso(request):
    return render(request, 'pago_exitoso.html')

import stripe
from django.conf import settings
from django.shortcuts import redirect

stripe.api_key = settings.STRIPE_SECRET_KEY


def crear_checkout(request):

    session = stripe.checkout.Session.create(

        payment_method_types=['card'],

        client_reference_id=request.user.id,  # 🔥 importante

        line_items=[{
            'price_data': {
                'currency': 'mxn',
                'product_data': {
                    'name': 'Suscripción mensual',
                },
                'unit_amount': 29900,  # $299 MXN
            },
            'quantity': 1,
        }],

        mode='payment',

        success_url='http://127.0.0.1:8000/pago-exitoso/',
        cancel_url='http://127.0.0.1:8000/suscripcion/',
    )

    return redirect(session.url)


import stripe
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User

stripe.api_key = settings.STRIPE_SECRET_KEY


@csrf_exempt
def stripe_webhook(request):

    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except Exception as e:
        return HttpResponse(status=400)

    # 🔥 PAGO COMPLETADO
    if event['type'] == 'checkout.session.completed':

        session = event['data']['object']
        user_id = session.client_reference_id


        if user_id:
            user = User.objects.get(id=user_id)
            profile = user.profile

            now = timezone.now()

            profile.subscription_start = now
            profile.subscription_end = now + timedelta(days=30)
            profile.grace_period_end = profile.subscription_end + timedelta(days=5)
            profile.is_active_subscription = True

            profile.save()

    return HttpResponse(status=200)