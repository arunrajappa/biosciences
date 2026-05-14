from django.core.management.base import BaseCommand
from chem_lab.models import Element, Molecule


# fmt: (atomic_num, symbol, name, weight, period, group, category, valence_e, max_bonds, color_hex, electronegativity, electron_config, description)
ELEMENTS = [
    # Period 1
    (1,  'H',  'Hydrogen',    1.008,   1,  1,  'nonmetal',       1, 1, '#FFFFFF', 2.20, '1s¹',         'The most abundant element in the universe. Forms water with oxygen.'),
    (2,  'He', 'Helium',      4.003,   1, 18,  'noble_gas',       2, 0, '#D9FFFF', None, '1s²',         'Noble gas — completely stable, forms no bonds under normal conditions.'),
    # Period 2
    (3,  'Li', 'Lithium',     6.941,   2,  1,  'alkali_metal',    1, 1, '#CC80FF', 0.98, '[He]2s¹',     'Lightest metal. Used in batteries and mood-stabilizing medication.'),
    (4,  'Be', 'Beryllium',   9.012,   2,  2,  'alkaline_earth',  2, 2, '#C2FF00', 1.57, '[He]2s²',     'Lightweight metal used in aerospace alloys.'),
    (5,  'B',  'Boron',      10.811,   2, 13,  'metalloid',       3, 3, '#FFB5B5', 2.04, '[He]2s²2p¹', 'Metalloid found in borax. Essential micronutrient for plants.'),
    (6,  'C',  'Carbon',     12.011,   2, 14,  'nonmetal',        4, 4, '#404040', 2.55, '[He]2s²2p²', 'The backbone of all organic life. Forms 4 bonds — the most versatile element.'),
    (7,  'N',  'Nitrogen',   14.007,   2, 15,  'nonmetal',        5, 3, '#3050F8', 3.04, '[He]2s²2p³', '78% of our atmosphere. Essential for amino acids and DNA.'),
    (8,  'O',  'Oxygen',     15.999,   2, 16,  'nonmetal',        6, 2, '#FF0D0D', 3.44, '[He]2s²2p⁴', 'We breathe it! Also makes up most of water and many biological molecules.'),
    (9,  'F',  'Fluorine',   18.998,   2, 17,  'halogen',         7, 1, '#90E050', 3.98, '[He]2s²2p⁵', 'Most electronegative element. Found in toothpaste (fluoride).'),
    (10, 'Ne', 'Neon',       20.180,   2, 18,  'noble_gas',       8, 0, '#B3E3F5', None, '[He]2s²2p⁶', 'Noble gas used in neon signs. Completely inert.'),
    # Period 3
    (11, 'Na', 'Sodium',     22.990,   3,  1,  'alkali_metal',    1, 1, '#AB5CF2', 0.93, '[Ne]3s¹',     'Half of table salt (NaCl). Critical for nerve impulses.'),
    (12, 'Mg', 'Magnesium',  24.305,   3,  2,  'alkaline_earth',  2, 2, '#8AFF00', 1.31, '[Ne]3s²',     'Center of chlorophyll — plants use it for photosynthesis.'),
    (13, 'Al', 'Aluminum',   26.982,   3, 13,  'post_transition', 3, 3, '#BFA6A6', 1.61, '[Ne]3s²3p¹', 'Most abundant metal in Earth\'s crust. Lightweight and corrosion-resistant.'),
    (14, 'Si', 'Silicon',    28.086,   3, 14,  'metalloid',       4, 4, '#F0C8A0', 1.90, '[Ne]3s²3p²', 'Basis of computer chips. Second most abundant element in Earth\'s crust.'),
    (15, 'P',  'Phosphorus', 30.974,   3, 15,  'nonmetal',        5, 3, '#FF8000', 2.19, '[Ne]3s²3p³', 'Critical for DNA, RNA, and ATP (the cell\'s energy currency).'),
    (16, 'S',  'Sulfur',     32.060,   3, 16,  'nonmetal',        6, 2, '#FFFF30', 2.58, '[Ne]3s²3p⁴', 'Found in amino acids (cysteine, methionine). Gives garlic its smell.'),
    (17, 'Cl', 'Chlorine',   35.450,   3, 17,  'halogen',         7, 1, '#1FF01F', 3.16, '[Ne]3s²3p⁵', 'Half of table salt. Used to disinfect drinking water.'),
    (18, 'Ar', 'Argon',      39.948,   3, 18,  'noble_gas',       8, 0, '#80D1E3', None, '[Ne]3s²3p⁶', 'Noble gas making up ~1% of atmosphere. Used in welding.'),
    # Period 4
    (19, 'K',  'Potassium',  39.098,   4,  1,  'alkali_metal',    1, 1, '#8F40D4', 0.82, '[Ar]4s¹',     'Essential electrolyte — your heart needs it to beat properly.'),
    (20, 'Ca', 'Calcium',    40.078,   4,  2,  'alkaline_earth',  2, 2, '#3DFF00', 1.00, '[Ar]4s²',     'Main component of bones and teeth. Also signals muscle contraction.'),
    (21, 'Sc', 'Scandium',   44.956,   4,  3,  'transition_metal',2, 3, '#E6E6E6', 1.36, '[Ar]3d¹4s²', 'Rare metal used in aerospace and sports equipment.'),
    (22, 'Ti', 'Titanium',   47.867,   4,  4,  'transition_metal',2, 4, '#BFC2C7', 1.54, '[Ar]3d²4s²', 'Strong, lightweight, biocompatible — used in medical implants.'),
    (23, 'V',  'Vanadium',   50.942,   4,  5,  'transition_metal',2, 5, '#A6A6AB', 1.63, '[Ar]3d³4s²', 'Used in steel alloys. Trace amounts needed by some organisms.'),
    (24, 'Cr', 'Chromium',   51.996,   4,  6,  'transition_metal',1, 6, '#8A99C7', 1.66, '[Ar]3d⁵4s¹', 'Gives rubies and emeralds their color. Essential trace element.'),
    (25, 'Mn', 'Manganese',  54.938,   4,  7,  'transition_metal',2, 7, '#9C7AC7', 1.55, '[Ar]3d⁵4s²', 'Essential for photosynthesis — part of the oxygen-evolving complex.'),
    (26, 'Fe', 'Iron',       55.845,   4,  8,  'transition_metal',2, 6, '#E06633', 1.83, '[Ar]3d⁶4s²', 'Center of hemoglobin — carries oxygen in your blood.'),
    (27, 'Co', 'Cobalt',     58.933,   4,  9,  'transition_metal',2, 4, '#F090A0', 1.88, '[Ar]3d⁷4s²', 'Center of vitamin B12. Essential for nerve function.'),
    (28, 'Ni', 'Nickel',     58.693,   4, 10,  'transition_metal',2, 4, '#50D050', 1.91, '[Ar]3d⁸4s²', 'Used in enzymes of some bacteria. Common in alloys.'),
    (29, 'Cu', 'Copper',     63.546,   4, 11,  'transition_metal',1, 2, '#C88033', 1.90, '[Ar]3d¹⁰4s¹','Center of many oxidase enzymes. Essential trace element.'),
    (30, 'Zn', 'Zinc',       65.380,   4, 12,  'transition_metal',2, 2, '#7D80B0', 1.65, '[Ar]3d¹⁰4s²','Used in over 300 enzymes. Essential for immune function.'),
    (31, 'Ga', 'Gallium',    69.723,   4, 13,  'post_transition', 3, 3, '#C28F8F', 1.81, '[Ar]3d¹⁰4s²4p¹','Melts near room temperature. Used in semiconductors.'),
    (32, 'Ge', 'Germanium',  72.630,   4, 14,  'metalloid',       4, 4, '#668F8F', 2.01, '[Ar]3d¹⁰4s²4p²','Metalloid used in fiber optics and semiconductors.'),
    (33, 'As', 'Arsenic',    74.922,   4, 15,  'metalloid',       5, 3, '#BD80E3', 2.18, '[Ar]3d¹⁰4s²4p³','Toxic metalloid. Trace amounts used in some semiconductors.'),
    (34, 'Se', 'Selenium',   78.971,   4, 16,  'nonmetal',        6, 2, '#FFA100', 2.55, '[Ar]3d¹⁰4s²4p⁴','Essential trace element — found in selenocysteine (the 21st amino acid!).'),
    (35, 'Br', 'Bromine',    79.904,   4, 17,  'halogen',         7, 1, '#A62929', 2.96, '[Ar]3d¹⁰4s²4p⁵','One of only two liquid elements at room temp. Used in flame retardants.'),
    (36, 'Kr', 'Krypton',    83.798,   4, 18,  'noble_gas',       8, 0, '#5CB8D1', None, '[Ar]3d¹⁰4s²4p⁶','Noble gas used in some lasers and lighting.'),
    # Period 5 (selected biologically/chemically important)
    (37, 'Rb', 'Rubidium',   85.468,   5,  1,  'alkali_metal',    1, 1, '#702EB0', 0.82, '[Kr]5s¹',     'Alkali metal similar to potassium. Used in atomic clocks.'),
    (38, 'Sr', 'Strontium',  87.620,   5,  2,  'alkaline_earth',  2, 2, '#00FF00', 0.95, '[Kr]5s²',     'Similar to calcium — can be incorporated into bones.'),
    (42, 'Mo', 'Molybdenum', 95.950,   5,  6,  'transition_metal',1, 6, '#54B5B5', 2.16, '[Kr]4d⁵5s¹', 'Essential for nitrogen fixation enzymes (nitrogenase).'),
    (47, 'Ag', 'Silver',    107.868,   5, 11,  'transition_metal',1, 1, '#C0C0C0', 1.93, '[Kr]4d¹⁰5s¹','Antimicrobial properties. Used in wound dressings.'),
    (50, 'Sn', 'Tin',       118.710,   5, 14,  'post_transition', 4, 4, '#668080', 1.96, '[Kr]4d¹⁰5s²5p²','Used in bronze (with copper). Essential trace element.'),
    (53, 'I',  'Iodine',    126.904,   5, 17,  'halogen',         7, 1, '#940094', 2.66, '[Kr]4d¹⁰5s²5p⁵','Essential for thyroid hormones. Deficiency causes goiter.'),
    (54, 'Xe', 'Xenon',     131.293,   5, 18,  'noble_gas',       8, 0, '#429EB0', None, '[Kr]4d¹⁰5s²5p⁶','Noble gas used as an anesthetic and in ion propulsion.'),
    # Period 6 (selected)
    (56, 'Ba', 'Barium',    137.327,   6,  2,  'alkaline_earth',  2, 2, '#00C900', 0.89, '[Xe]6s²',     'Used in barium swallow X-rays to image the digestive tract.'),
    (78, 'Pt', 'Platinum',  195.084,   6, 10,  'transition_metal',1, 4, '#D0D0E0', 2.28, '[Xe]4f¹⁴5d⁹6s¹','Used in cisplatin cancer chemotherapy drugs.'),
    (79, 'Au', 'Gold',      196.967,   6, 11,  'transition_metal',1, 3, '#FFD123', 2.54, '[Xe]4f¹⁴5d¹⁰6s¹','Noble, unreactive. Used in nanomedicine and diagnostic tests.'),
    (80, 'Hg', 'Mercury',   200.592,   6, 12,  'transition_metal',2, 2, '#B8B8D0', 2.00, '[Xe]4f¹⁴5d¹⁰6s²','Only liquid metal at room temperature. Toxic to nervous system.'),
    (82, 'Pb', 'Lead',      207.200,   6, 14,  'post_transition', 4, 4, '#575961', 2.33, '[Xe]4f¹⁴5d¹⁰6s²6p²','Dense metal. Neurotoxic, especially to children. Used in batteries.'),
]

# Molecule structures: atoms as [{id, element}], bonds as [{from, to, order}]
MOLECULES = [
    {
        'name': 'Hydrogen Gas',
        'formula': 'H₂',
        'iupac_name': 'dihydrogen',
        'category': 'inorganic',
        'description': 'Two hydrogen atoms sharing one electron each — the simplest molecule. Most abundant molecule in the universe.',
        'celebration': 'You made H₂! Hydrogen gas powers fuel cells and was the first element formed after the Big Bang.',
        'fun_fact': 'The Sun fuses hydrogen into helium to produce its energy — 620 million tonnes per second!',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}],
        },
    },
    {
        'name': 'Oxygen Gas',
        'formula': 'O₂',
        'iupac_name': 'dioxygen',
        'category': 'inorganic',
        'description': 'Two oxygen atoms joined by a double bond. We breathe this to power our cells via cellular respiration.',
        'celebration': 'Breathe in! You made O₂. Every breath you take relies on this double bond.',
        'fun_fact': 'Earth\'s oxygen-rich atmosphere is entirely due to photosynthetic life — it took 2 billion years to accumulate.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'O'}, {'id': 1, 'element': 'O'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 2}],
        },
    },
    {
        'name': 'Nitrogen Gas',
        'formula': 'N₂',
        'iupac_name': 'dinitrogen',
        'category': 'inorganic',
        'description': 'Two nitrogen atoms connected by a powerful triple bond. Makes up 78% of our atmosphere.',
        'celebration': 'N₂! That triple bond is incredibly strong — it takes specialized enzymes (nitrogenase) or lightning to break it.',
        'fun_fact': 'Nitrogen fixation — breaking N₂ to make it usable for life — is one of the most energy-intensive reactions in biology.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'N'}, {'id': 1, 'element': 'N'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 3}],
        },
    },
    {
        'name': 'Water',
        'formula': 'H₂O',
        'iupac_name': 'oxidane',
        'category': 'inorganic',
        'description': 'The molecule of life! One oxygen with two hydrogens. The bent shape (104.5°) gives water its extraordinary properties.',
        'celebration': 'You made water! Life as we know it is impossible without this molecule.',
        'fun_fact': 'Water is the only common substance that exists naturally in all three states on Earth\'s surface. Its high heat capacity buffers our climate.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'O'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}],
        },
    },
    {
        'name': 'Carbon Dioxide',
        'formula': 'CO₂',
        'iupac_name': 'carbon dioxide',
        'category': 'inorganic',
        'description': 'One carbon double-bonded to two oxygens. Plants absorb this and use sunlight to convert it into sugars.',
        'celebration': 'CO₂! Plants love this molecule — they use it as a carbon source to build everything from leaves to wood.',
        'fun_fact': 'Every carbon atom in your body was once CO₂ in the atmosphere, fixed by a plant or other photosynthetic organism.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'C'}, {'id': 1, 'element': 'O'}, {'id': 2, 'element': 'O'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 2}, {'from': 0, 'to': 2, 'order': 2}],
        },
    },
    {
        'name': 'Ammonia',
        'formula': 'NH₃',
        'iupac_name': 'azane',
        'category': 'inorganic',
        'description': 'One nitrogen bonded to three hydrogens. Pyramidal shape due to nitrogen\'s lone pair of electrons.',
        'celebration': 'Ammonia! The Haber-Bosch process that makes this molecule artificially feeds half of humanity.',
        'fun_fact': 'Your body produces ammonia as a byproduct of protein metabolism. Your liver converts it to urea so it can be safely excreted.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'N'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}, {'id': 3, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}, {'from': 0, 'to': 3, 'order': 1}],
        },
    },
    {
        'name': 'Methane',
        'formula': 'CH₄',
        'iupac_name': 'methane',
        'category': 'organic',
        'description': 'The simplest hydrocarbon. Carbon bonded to four hydrogens in a perfect tetrahedral shape.',
        'celebration': 'Methane! The first organic molecule. Natural gas is mostly methane.',
        'fun_fact': 'Methanogenic archaea (ancient microbes) produce methane in your gut and in swamps. Methane is also a potent greenhouse gas.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'C'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}, {'id': 3, 'element': 'H'}, {'id': 4, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}, {'from': 0, 'to': 3, 'order': 1}, {'from': 0, 'to': 4, 'order': 1}],
        },
    },
    {
        'name': 'Hydrogen Fluoride',
        'formula': 'HF',
        'iupac_name': 'hydrogen fluoride',
        'category': 'inorganic',
        'description': 'Hydrogen bonded to fluorine — the most electronegative element. Forms extremely strong hydrogen bonds.',
        'celebration': 'HF! Fluorine is the most electronegative element — it grabs electrons harder than anything else.',
        'fun_fact': 'Fluoride ions (F⁻) in toothpaste replace hydroxyl groups in tooth enamel, making it harder and more acid-resistant.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'F'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}],
        },
    },
    {
        'name': 'Hydrogen Chloride',
        'formula': 'HCl',
        'iupac_name': 'hydrogen chloride',
        'category': 'inorganic',
        'description': 'Hydrogen bonded to chlorine. Dissolved in water it becomes hydrochloric acid — the acid in your stomach!',
        'celebration': 'HCl! Your stomach makes this to digest food and kill bacteria.',
        'fun_fact': 'Parietal cells in your stomach lining pump H⁺ and Cl⁻ separately, generating HCl at pH ~1.5 — acidic enough to dissolve metal.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'Cl'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}],
        },
    },
    {
        'name': 'Hydrogen Sulfide',
        'formula': 'H₂S',
        'iupac_name': 'hydrogen sulfide',
        'category': 'inorganic',
        'description': 'Like water, but with sulfur instead of oxygen. Responsible for the smell of rotten eggs.',
        'celebration': 'H₂S! Smells terrible, but some deep-sea bacteria use it as an energy source instead of sunlight.',
        'fun_fact': 'Hydrothermal vent ecosystems are powered by H₂S-oxidizing bacteria — life completely independent of sunlight.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'S'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}],
        },
    },
    {
        'name': 'Hydrogen Peroxide',
        'formula': 'H₂O₂',
        'iupac_name': 'dioxidane',
        'category': 'inorganic',
        'description': 'Like water but with an extra oxygen. Your immune cells produce this to kill bacteria.',
        'celebration': 'H₂O₂! Your white blood cells use this as a chemical weapon against pathogens.',
        'fun_fact': 'Bombardier beetles mix H₂O₂ with hydroquinone in a specialized chamber to shoot a boiling chemical spray at predators.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'O'}, {'id': 2, 'element': 'O'}, {'id': 3, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 1, 'to': 2, 'order': 1}, {'from': 2, 'to': 3, 'order': 1}],
        },
    },
    {
        'name': 'Sodium Chloride',
        'formula': 'NaCl',
        'iupac_name': 'sodium chloride',
        'category': 'inorganic',
        'description': 'Table salt! An ionic compound where sodium gives its electron to chlorine. Critical for nerve and muscle function.',
        'celebration': 'Salt! Your neurons use Na⁺ and Cl⁻ ions to fire electrical signals.',
        'fun_fact': 'The sodium-potassium pump in your cell membranes uses 1/3 of your body\'s total energy to maintain ion gradients.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'Na'}, {'id': 1, 'element': 'Cl'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}],
        },
    },
    {
        'name': 'Acetylene',
        'formula': 'C₂H₂',
        'iupac_name': 'ethyne',
        'category': 'organic',
        'description': 'Two carbons joined by a triple bond, each also bonded to one hydrogen. Linear molecule used in welding torches.',
        'celebration': 'Acetylene! That triple bond stores massive energy — welding torches burn this at over 3,500°C.',
        'fun_fact': 'Some insects and plants produce acetylene derivatives. Garlic\'s active compound (allicin) contains a related triple-bond structure.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'C'}, {'id': 2, 'element': 'C'}, {'id': 3, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 1}, {'from': 1, 'to': 2, 'order': 3}, {'from': 2, 'to': 3, 'order': 1}],
        },
    },
    {
        'name': 'Ethylene',
        'formula': 'C₂H₄',
        'iupac_name': 'ethene',
        'category': 'organic',
        'description': 'Two carbons with a double bond, each bonded to two hydrogens. A plant hormone that triggers fruit ripening.',
        'celebration': 'Ethylene! Fruits release this gas to tell neighboring fruits to ripen. Bananas in a bag ripen faster for this reason!',
        'fun_fact': 'Ancient Egyptians and Chinese independently discovered that burning incense near figs made them ripen faster — they were using ethylene without knowing it.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'C'}, {'id': 3, 'element': 'C'}, {'id': 4, 'element': 'H'}, {'id': 5, 'element': 'H'}],
            'bonds': [{'from': 0, 'to': 2, 'order': 1}, {'from': 1, 'to': 2, 'order': 1}, {'from': 2, 'to': 3, 'order': 2}, {'from': 3, 'to': 4, 'order': 1}, {'from': 3, 'to': 5, 'order': 1}],
        },
    },
    {
        'name': 'Ethane',
        'formula': 'C₂H₆',
        'iupac_name': 'ethane',
        'category': 'organic',
        'description': 'Two carbons with a single bond, each fully saturated with three hydrogens. The simplest C-C bond molecule.',
        'celebration': 'Ethane! Two carbons sharing a single bond — the foundation of all organic chemistry chains.',
        'fun_fact': 'Titan, Saturn\'s moon, has lakes and rivers of liquid methane and ethane. It\'s the only other body in the solar system known to have stable liquid on its surface.',
        'structure': {
            'atoms': [
                {'id': 0, 'element': 'C'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}, {'id': 3, 'element': 'H'},
                {'id': 4, 'element': 'C'}, {'id': 5, 'element': 'H'}, {'id': 6, 'element': 'H'}, {'id': 7, 'element': 'H'},
            ],
            'bonds': [
                {'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}, {'from': 0, 'to': 3, 'order': 1},
                {'from': 0, 'to': 4, 'order': 1},
                {'from': 4, 'to': 5, 'order': 1}, {'from': 4, 'to': 6, 'order': 1}, {'from': 4, 'to': 7, 'order': 1},
            ],
        },
    },
    {
        'name': 'Formaldehyde',
        'formula': 'CH₂O',
        'iupac_name': 'methanal',
        'category': 'organic',
        'description': 'The simplest aldehyde — one carbon double-bonded to oxygen, plus two hydrogens. The building block of many biological molecules.',
        'celebration': 'Formaldehyde! This simple molecule is central to carbon fixation in photosynthesis.',
        'fun_fact': 'The Calvin cycle in photosynthesis ultimately produces glyceraldehyde-3-phosphate, which traces back to formaldehyde-like intermediates.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'H'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'C'}, {'id': 3, 'element': 'O'}],
            'bonds': [{'from': 0, 'to': 2, 'order': 1}, {'from': 1, 'to': 2, 'order': 1}, {'from': 2, 'to': 3, 'order': 2}],
        },
    },
    {
        'name': 'Methanol',
        'formula': 'CH₃OH',
        'iupac_name': 'methanol',
        'category': 'organic',
        'description': 'Simplest alcohol — a methyl group with a hydroxyl (OH). Toxic to humans because we metabolize it to formaldehyde.',
        'celebration': 'Methanol! The hydroxyl group (–OH) is one of the most important functional groups in biochemistry.',
        'fun_fact': 'Your body has the same enzyme (alcohol dehydrogenase) that processes both methanol and ethanol — that\'s why ethanol is the antidote for methanol poisoning.',
        'structure': {
            'atoms': [
                {'id': 0, 'element': 'C'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}, {'id': 3, 'element': 'H'},
                {'id': 4, 'element': 'O'}, {'id': 5, 'element': 'H'},
            ],
            'bonds': [
                {'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}, {'from': 0, 'to': 3, 'order': 1},
                {'from': 0, 'to': 4, 'order': 1}, {'from': 4, 'to': 5, 'order': 1},
            ],
        },
    },
    {
        'name': 'Ethanol',
        'formula': 'C₂H₅OH',
        'iupac_name': 'ethanol',
        'category': 'organic',
        'description': 'Drinking alcohol. Two carbons with a hydroxyl group. Produced by yeast fermentation of sugars.',
        'celebration': 'Ethanol! Yeast have been making this for billions of years by fermenting glucose.',
        'fun_fact': 'Ethanol is metabolized by alcohol dehydrogenase to acetaldehyde (toxic — causes hangovers), then by aldehyde dehydrogenase to harmless acetate.',
        'structure': {
            'atoms': [
                {'id': 0, 'element': 'C'}, {'id': 1, 'element': 'H'}, {'id': 2, 'element': 'H'}, {'id': 3, 'element': 'H'},
                {'id': 4, 'element': 'C'}, {'id': 5, 'element': 'H'}, {'id': 6, 'element': 'H'},
                {'id': 7, 'element': 'O'}, {'id': 8, 'element': 'H'},
            ],
            'bonds': [
                {'from': 0, 'to': 1, 'order': 1}, {'from': 0, 'to': 2, 'order': 1}, {'from': 0, 'to': 3, 'order': 1},
                {'from': 0, 'to': 4, 'order': 1},
                {'from': 4, 'to': 5, 'order': 1}, {'from': 4, 'to': 6, 'order': 1},
                {'from': 4, 'to': 7, 'order': 1}, {'from': 7, 'to': 8, 'order': 1},
            ],
        },
    },
    {
        'name': 'Carbon Monoxide',
        'formula': 'CO',
        'iupac_name': 'carbon monoxide',
        'category': 'inorganic',
        'description': 'One carbon triple-bonded to one oxygen. Deadly because it binds hemoglobin 200× more tightly than oxygen.',
        'celebration': 'CO — carbon monoxide. Deadly in enclosed spaces because it outcompetes O₂ for hemoglobin binding.',
        'fun_fact': 'CO is also a signaling molecule in biology! At tiny concentrations, it helps regulate blood vessel dilation.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'C'}, {'id': 1, 'element': 'O'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 3}],
        },
    },
    {
        'name': 'Sulfur Dioxide',
        'formula': 'SO₂',
        'iupac_name': 'sulfur dioxide',
        'category': 'inorganic',
        'description': 'Sulfur bonded to two oxygens. Released by volcanoes and burning fossil fuels — a cause of acid rain.',
        'celebration': 'SO₂! Volcanoes release massive amounts of this — ancient volcanic eruptions reshaped Earth\'s atmosphere.',
        'fun_fact': 'SO₂ is used as a preservative in wine and dried fruits (listed as "sulfites" on labels). Some people are sensitive to it.',
        'structure': {
            'atoms': [{'id': 0, 'element': 'S'}, {'id': 1, 'element': 'O'}, {'id': 2, 'element': 'O'}],
            'bonds': [{'from': 0, 'to': 1, 'order': 2}, {'from': 0, 'to': 2, 'order': 2}],
        },
    },
    {
        'name': 'Urea',
        'formula': 'CH₄N₂O',
        'iupac_name': 'urea',
        'category': 'biological',
        'description': 'The main nitrogen waste product in mammals. Your liver makes this from ammonia to safely dispose of excess nitrogen.',
        'celebration': 'Urea! Your liver makes this every day to safely dispose of protein breakdown products.',
        'fun_fact': 'In 1828, Friedrich Wöhler synthesized urea in the lab — the first time an organic compound was made from inorganic materials. It disproved "vital force" theory and launched modern biochemistry.',
        'structure': {
            'atoms': [
                {'id': 0, 'element': 'O'}, {'id': 1, 'element': 'C'},
                {'id': 2, 'element': 'N'}, {'id': 3, 'element': 'H'}, {'id': 4, 'element': 'H'},
                {'id': 5, 'element': 'N'}, {'id': 6, 'element': 'H'}, {'id': 7, 'element': 'H'},
            ],
            'bonds': [
                {'from': 1, 'to': 0, 'order': 2},
                {'from': 1, 'to': 2, 'order': 1}, {'from': 2, 'to': 3, 'order': 1}, {'from': 2, 'to': 4, 'order': 1},
                {'from': 1, 'to': 5, 'order': 1}, {'from': 5, 'to': 6, 'order': 1}, {'from': 5, 'to': 7, 'order': 1},
            ],
        },
    },
]


class Command(BaseCommand):
    help = 'Seed the database with elements and molecules'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing data first')

    def handle(self, *args, **options):
        if options['reset']:
            Element.objects.all().delete()
            Molecule.objects.all().delete()
            self.stdout.write('Cleared existing data.')

        self._seed_elements()
        self._seed_molecules()
        self.stdout.write(self.style.SUCCESS('Seeding complete.'))

    def _seed_elements(self):
        created = 0
        for row in ELEMENTS:
            (atomic_num, symbol, name, weight, period, group, category,
             valence_e, max_bonds, color_hex, electronegativity, electron_config, description) = row
            _, was_created = Element.objects.update_or_create(
                atomic_number=atomic_num,
                defaults=dict(
                    symbol=symbol,
                    name=name,
                    atomic_weight=weight,
                    period=period,
                    group=group,
                    category=category,
                    valence_electrons=valence_e,
                    max_bonds=max_bonds,
                    color_hex=color_hex,
                    electronegativity=electronegativity,
                    electron_config=electron_config,
                    description=description,
                ),
            )
            if was_created:
                created += 1
        self.stdout.write(f'Elements: {created} created / {len(ELEMENTS) - created} updated.')

    def _seed_molecules(self):
        created = 0
        for data in MOLECULES:
            _, was_created = Molecule.objects.update_or_create(
                formula=data['formula'],
                name=data['name'],
                defaults=dict(
                    iupac_name=data.get('iupac_name', ''),
                    category=data['category'],
                    description=data['description'],
                    celebration=data['celebration'],
                    fun_fact=data.get('fun_fact', ''),
                    structure=data['structure'],
                ),
            )
            if was_created:
                created += 1
        self.stdout.write(f'Molecules: {created} created / {len(MOLECULES) - created} updated.')
