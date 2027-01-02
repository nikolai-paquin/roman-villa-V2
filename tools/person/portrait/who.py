"""One line of numbers for everybody, for the scripts that fit and paint a head. Most of it follows from people.py (sex, years, hair); what one face needs besides stands in OWN.
loose: hair in the colour of skin hangs beside the jaw; hair: how deep the skull lies under the outline of the hair, metres; shaved: the scalp gets stubble; grey: a beard or stubble without colour (1 = all of it); snow: from this height over the eyes on everything without colour is hair; fat: how far the shapes for weight may go; long: how far the neck may grow to get the shoulders under the cloth; less: shapes held back; blotch, folds, lines, even, sided, ruddy, dull: how much of what the portrait shows is kept (skin.py)."""
from people import PEOPLE, S
NECK = {'neck-scale-depth-decr': .35, 'neck-double-incr': .3, 'measure-neck-circ-decr': .35, 'neck-scale-horiz-incr': .5}      # the neck comes from the villa's own body (place.py): here it must only not disturb the jaw
OWN = {
 'picker': dict(tone=(1.22, 1.32, 1.42), loose=True), 'guard2': dict(tone=(1.08, 1.11, 1.14)),      # the palest skin of all
 'cook': dict(fat=2.2), 'neighbour': dict(fat=2.2, grey=1.), 'escort': dict(), 'owner': dict(fat=1.5),
 'shepherd': dict(grey=1., snow=.100), 'gardener': dict(grey=1.), 'carter': dict(grey=1.), 'overseer': dict(grey=1.), 'captain': dict(grey=1.), 'presser2': dict(grey=1.), 'piper': dict(grey=.7),
}
WHO = {n: {**dict(sex='female' if s == 'f' else 'male', years=y, age=min(1., max(0., (y-18)/52)), new=True, hair_='S' if h == S else 'T' if s == 'f' else 'C', hair=.013 if s == 'f' else .009, less=dict(NECK)), **(dict(shaved=True) if h == S else {}), **{k: ({**NECK, **v} if k == 'less' else v) for k, v in OWN.get(n, {}).items()}} for n, (s, y, w, h, l, e) in PEOPLE.items()}
