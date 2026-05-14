from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('chem-lab/', include('chem_lab.urls', namespace='chem_lab')),
    path('', RedirectView.as_view(url='/chem-lab/', permanent=False)),
]
