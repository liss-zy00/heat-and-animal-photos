"""Second check, part 2 (run second_check_world.py first). EXPLORATORY: designed after the main result was seen.
Inside the same person and day: odds that a photo from 11:00 to 17:00 shows the animal and not a plant, against the rest of the day; hot divided by cool days."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('HEAT_DATA', os.path.join(HERE, '../data')); OUT = os.path.join(HERE, '../results')
NAME = {1: 'reptiles', 2: 'butterflies', 3: 'bees', 4: 'dragonflies', 5: 'birds', 6: 'mammals', 8: 'fungi_galls'}
d = pd.read_parquet(DATA + '/second_check.parquet', columns=['g', 'ob', 'dia', 'q', 'mid', 'bl']); rng = np.random.default_rng(2); plants = d[d.g == 7]; L = []
for g, n in NAME.items():
    x = pd.concat([d[d.g == g], plants]); x['an'] = (x.g == g).astype(int); T = x.groupby(['ob', 'dia', 'q', 'bl', 'an', 'mid']).size().unstack(['an', 'mid'], fill_value=0)
    a, b, c, e = [T[z].to_numpy(float) for z in ((1, 1), (1, 0), (0, 1), (0, 0))]; S = a + b + c + e
    o = pd.DataFrame(dict(R=a * e / S, S=b * c / S, q=T.index.get_level_values('q'), bl=T.index.get_level_values('bl'))); use = (o.R + o.S) > 0
    A = o[use].groupby(['bl', 'q'])[['R', 'S']].sum().unstack('q', fill_value=0).to_numpy(); m = len(A)          # R cool, R hot, S cool, S hot
    f = lambda Z: np.log(Z[1] / Z[3]) - np.log(Z[0] / Z[2]); B = [f(A[rng.integers(0, m, m)].sum(0)) for _ in range(1000)]; lo, hi = np.exp(np.percentile(B, [2.5, 97.5]))
    L.append(dict(group=n, odds_ratio=np.exp(f(A.sum(0))), lo=lo, hi=hi, useful_outings=int(use.sum())))
F = pd.DataFrame(L).round(3); F.to_csv(OUT + '/second_check_outing.csv', index=False); print(F.to_string())
