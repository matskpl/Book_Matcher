from django.urls import path
from . import views
from users.views import tinder
urlpatterns = [
    path('', tinder, name='home'),
]
