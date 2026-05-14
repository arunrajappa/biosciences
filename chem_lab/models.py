from django.db import models


class Element(models.Model):
    CATEGORY_CHOICES = [
        ('nonmetal', 'Nonmetal'),
        ('noble_gas', 'Noble Gas'),
        ('alkali_metal', 'Alkali Metal'),
        ('alkaline_earth', 'Alkaline Earth Metal'),
        ('metalloid', 'Metalloid'),
        ('halogen', 'Halogen'),
        ('post_transition', 'Post-Transition Metal'),
        ('transition_metal', 'Transition Metal'),
        ('lanthanide', 'Lanthanide'),
        ('actinide', 'Actinide'),
    ]

    atomic_number = models.PositiveIntegerField(unique=True)
    symbol = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=50)
    atomic_weight = models.FloatField()
    period = models.PositiveIntegerField()
    group = models.PositiveIntegerField(null=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    valence_electrons = models.PositiveIntegerField()
    max_bonds = models.PositiveIntegerField(help_text='Maximum covalent bonds this element typically forms')
    color_hex = models.CharField(max_length=7, help_text='CPK color in #RRGGBB format')
    electronegativity = models.FloatField(null=True, blank=True)
    electron_config = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['atomic_number']

    def __str__(self):
        return f'{self.symbol} - {self.name} (Z={self.atomic_number})'

    def to_dict(self):
        return {
            'atomic_number': self.atomic_number,
            'symbol': self.symbol,
            'name': self.name,
            'atomic_weight': self.atomic_weight,
            'period': self.period,
            'group': self.group,
            'category': self.category,
            'valence_electrons': self.valence_electrons,
            'max_bonds': self.max_bonds,
            'color_hex': self.color_hex,
            'electronegativity': self.electronegativity,
            'description': self.description,
        }


class Molecule(models.Model):
    CATEGORY_CHOICES = [
        ('inorganic', 'Inorganic'),
        ('organic', 'Organic'),
        ('biological', 'Biological'),
    ]

    name = models.CharField(max_length=100)
    formula = models.CharField(max_length=50)
    iupac_name = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    celebration = models.CharField(max_length=250)
    fun_fact = models.TextField(blank=True)
    # JSON: {"atoms": [{"id": int, "element": str}], "bonds": [{"from": int, "to": int, "order": int}]}
    structure = models.JSONField()
    # Precomputed degree-sequence signature for fast matching
    signature = models.CharField(max_length=500, blank=True, editable=False)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.name} ({self.formula})'

    def save(self, *args, **kwargs):
        self.signature = self._compute_signature()
        super().save(*args, **kwargs)

    def _compute_signature(self):
        atoms = self.structure.get('atoms', [])
        bonds = self.structure.get('bonds', [])
        degree = {a['id']: 0 for a in atoms}
        for b in bonds:
            degree[b['from']] = degree.get(b['from'], 0) + b.get('order', 1)
            degree[b['to']] = degree.get(b['to'], 0) + b.get('order', 1)
        parts = sorted(f"{a['element']}:{degree[a['id']]}" for a in atoms)
        return '|'.join(parts)

    def to_dict(self):
        return {
            'id': self.pk,
            'name': self.name,
            'formula': self.formula,
            'iupac_name': self.iupac_name,
            'category': self.category,
            'description': self.description,
            'celebration': self.celebration,
            'fun_fact': self.fun_fact,
            'structure': self.structure,
            'signature': self.signature,
        }
