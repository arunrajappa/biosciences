import json
from django.shortcuts import render
from django.http import JsonResponse
from .models import Element, Molecule


def home(request):
    return render(request, 'chem_lab/home.html')


def workbench(request):
    elements = list(Element.objects.values(
        'atomic_number', 'symbol', 'name', 'atomic_weight',
        'period', 'group', 'category', 'valence_electrons',
        'max_bonds', 'color_hex', 'electronegativity', 'description',
    ))
    molecules = [m.to_dict() for m in Molecule.objects.all()]

    context = {
        'elements_json': json.dumps(elements),
        'molecules_json': json.dumps(molecules),
    }
    return render(request, 'chem_lab/workbench.html', context)


def periodic_table(request):
    elements = Element.objects.all()
    lanthanides, actinides = [], []
    # grid[period][group] = element or None
    grid = [[None] * 19 for _ in range(8)]  # 1-indexed; row 0 and col 0 unused

    for el in elements:
        if el.category == 'lanthanide':
            lanthanides.append(el)
        elif el.category == 'actinide':
            actinides.append(el)
        elif el.group and 1 <= el.period <= 7 and 1 <= el.group <= 18:
            grid[el.period][el.group] = el

    # Build a list of rows with (group, element_or_None) for template iteration
    rows = []
    for period in range(1, 8):
        cells = []
        for group in range(1, 19):
            cells.append((group, grid[period][group]))
        rows.append({'period': period, 'cells': cells})

    context = {
        'rows': rows,
        'lanthanides': lanthanides,
        'actinides': actinides,
        'category_labels': Element.CATEGORY_CHOICES,
    }
    return render(request, 'chem_lab/periodic_table.html', context)


def api_elements(request):
    elements = list(Element.objects.values(
        'atomic_number', 'symbol', 'name', 'atomic_weight',
        'period', 'group', 'category', 'valence_electrons',
        'max_bonds', 'color_hex', 'electronegativity',
    ))
    return JsonResponse({'elements': elements})


def api_molecules(request):
    molecules = [m.to_dict() for m in Molecule.objects.all()]
    return JsonResponse({'molecules': molecules})
