from django.shortcuts import redirect, render   
from django.utils import timezone
from django.urls import reverse
from .models import Punishment
class PunishmentMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        if request.user.is_authenticated and not request.user.is_staff:
            active_punishment = Punishment.objects.filter(
                user=request.user,
                is_active=True,
                end_date__gt=timezone.now()
            ).first()
            if active_punishment:
                allowed_urls = [
                    reverse('logout'),
                    reverse('punishment_page'),
                ]
                if request.path not in allowed_urls:
                    return redirect('punishment_page')
        response = self.get_response(request)
        return response