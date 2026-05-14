from django.contrib import admin
from .models import Element, Molecule


@admin.register(Element)
class ElementAdmin(admin.ModelAdmin):
    list_display = ['atomic_number', 'symbol', 'name', 'category', 'max_bonds', 'color_hex']
    list_filter = ['category', 'period']
    search_fields = ['symbol', 'name']
    ordering = ['atomic_number']


@admin.register(Molecule)
class MoleculeAdmin(admin.ModelAdmin):
    list_display = ['name', 'formula', 'category', 'signature']
    list_filter = ['category']
    search_fields = ['name', 'formula']
    readonly_fields = ['signature']
