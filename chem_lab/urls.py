from django.urls import path
from . import views

app_name = 'chem_lab'

urlpatterns = [
    path('', views.home, name='home'),
    path('workbench/', views.workbench, name='workbench'),
    path('periodic-table/', views.periodic_table, name='periodic_table'),
    path('api/elements/', views.api_elements, name='api_elements'),
    path('api/molecules/', views.api_molecules, name='api_molecules'),
]
