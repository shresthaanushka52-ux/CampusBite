from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from orders.models import Food
from orders.views import staff_dashboard
def home(request):

    foods = Food.objects.filter(available=True)

    return render(request, 'index.html', {
        'foods': foods
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('orders/', include('orders.urls')),
    path('', home, name='home'),

    path('staff/', staff_dashboard, name='staff_dashboard'),
]