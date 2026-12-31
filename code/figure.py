"""Figure: the part of the people and the part of the animals, by group."""
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
NAME = {'reptiles': 'Reptiles', 'butterflies': 'Butterflies', 'bees': 'Bees', 'dragonflies': 'Dragonflies', 'birds': 'Birds', 'mammals': 'Mammals', 'fungi_galls': 'Fungi and galls\n(control)'}
W = pd.read_csv(OUT + '/rest_of_world.csv'); BLUE, ORANGE = '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': '#0b0b0b', 'axes.labelcolor': '#52514e', 'xtick.color': '#52514e', 'ytick.color': '#0b0b0b'})
f, ax = plt.subplots(1, 2, figsize=(12, 6), sharex=True, sharey=True)
for a, T, title in ((ax[0], pd.read_csv(OUT + '/main.csv'), 'Main test: 42 regions'), (ax[1], W[W.version == 'corrected'], 'Repeat: rest of the world')):
    T = T.set_index(['group', 'measure'])
    for i, g in enumerate(NAME):
        for m, c, d, k in (('people_share', BLUE, -.16, 'o'), ('animals_share', ORANGE, .16, 'D')):
            r = T.loc[(g, m)]; a.plot([r.lo * 100, r.hi * 100], [i + d] * 2, color=c, lw=2); a.plot(r.m * 100, i + d, k, color=c, ms=8, mec='white', mew=1.5)
            a.text(r.hi * 100 + .3, i + d, f'{r.m * 100:+.1f}'.replace('-', '−'), va='center', fontsize=9, color='#52514e')
    a.axvline(0, color='#8a8985', lw=1); a.set_title(title, loc='left', fontsize=11); a.set_xlabel('percentage points'); a.grid(axis='x', color='#e8e7e1', lw=.6); a.set_axisbelow(True); a.tick_params(length=0)
    for s in a.spines.values(): s.set_visible(False)
ax[0].set_yticks(range(7), list(NAME.values())); ax[0].invert_yaxis(); ax[0].set_xlim(-10, 6)
f.legend(handles=[plt.Line2D([], [], color=c, marker=k, lw=2, ms=8, label=l) for c, k, l in ((BLUE, 'o', 'part of the people'), (ORANGE, 'D', 'part of the animals'))], loc='lower center', ncol=2, frameon=False)
f.text(.012, .955, 'On hot days, fewer photos are taken from 11:00 to 17:00', fontsize=14.5, fontweight='bold')
f.text(.012, .915, 'Change in the share of photos, hot minus cool days of the same month and place. Lines: 95 % intervals.', fontsize=10, color='#52514e')
f.tight_layout(rect=(0, .05, 1, .90)); f.savefig(FIG + '/heat.png', dpi=120)
