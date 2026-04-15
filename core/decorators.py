from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone
from .models import Profile


def subscription_required(view_func):

    def wrapper(request, *args, **kwargs):

        if request.user.is_staff:
            return view_func(request, *args, **kwargs)

        profile, _ = Profile.objects.get_or_create(user=request.user)

        now = timezone.now().date()

        # 🚨 SIN SUSCRIPCIÓN
        if not profile.subscription_end:
            messages.error(
                request,
                'Necesitas una suscripción activa para acceder.'
            )
            return redirect('suscripcion')


        # ⚠️ GRACIA (PRIMERO)
        if (profile.subscription_end
            and profile.subscription_end.date() <= now <= profile.grace_period_end.date()
        ):
            days_left = (profile.grace_period_end.date() - now).days

            if days_left <= 0:
                days_left = 1

            fecha = profile.grace_period_end.strftime("%d/%m/%Y")

            messages.warning(
                request,
                f'Tu suscripción venció. Te queda {days_left} día(s). Fecha límite: {fecha}.'
            )

            return view_func(request, *args, **kwargs)

        # ✅ ACTIVA
        if now <= profile.subscription_end.date():
            return view_func(request, *args, **kwargs)

        # ❌ EXPIRADA
        messages.error(
            request,
            'Tu suscripción expiró. Renueva para continuar.'
        )
        return redirect('suscripcion')

    return wrapper