"""Second check, written separately (does not use common.py): whole world, CPC weather, odds ratio (Mantel-Haenszel) inside the same cell and month.
Odds that a photo is taken from 11:00 to 17:00, hot against cool days, animal divided by plant. Errors: blocks of 15 degrees are redrawn."""
import glob, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('HEAT_DATA', os.path.join(HERE, '../data')); OUT = os.path.join(HERE, '../results')
NAME = {1: 'reptiles', 2: 'butterflies', 3: 'bees', 4: 'dragonflies', 5: 'birds', 6: 'mammals', 8: 'fungi_galls'}

def one(f): d = pd.read_parquet(f); return d[(d.g > 0) & (d.g < 9)]
d = pd.concat(map(one, sorted(glob.glob(DATA + '/photos/*.parquet'))), ignore_index=True)
d['i'] = ((d.lat + 90) // 1.5).clip(0, 119).astype(int); d['j'] = ((d.lon + 180) // 1.5).clip(0, 239).astype(int); d = d.drop(columns=['lat', 'lon'])
t = pd.Timestamp('1970-01-01') + pd.to_timedelta(d.dia, unit='D'); d['y'] = t.dt.year; d['m'] = t.dt.month; d['n'] = t.dt.day_of_year - 1; d = d[(d.y >= 2016) & (d.y <= 2025)]
tx, q = np.full(len(d), np.nan), np.full(len(d), -1); yy, ii, jj, nn = [d[k].to_numpy() for k in ('y', 'i', 'j', 'n')]
for y in range(2016, 2026):
    a = np.load(f'{DATA}/cpc/tmax_{y}.npz')['x'].astype('f4'); p = np.load(f'{DATA}/cpc/precip_{y}.npz')['x'].astype('f4'); a[a < -900] = np.nan; a /= 10
    month = pd.date_range(f'{y}-01-01', periods=len(a)).month.to_numpy(); lab = np.full(a.shape, -1, 'i1'); dry = (p >= 0) & (p < 10)
    for m in range(1, 13):
        k = np.where(month == m)[0]; x = np.where(dry[k], a[k], np.nan); c = np.isfinite(x).sum(0); third = (c / 3).astype(int); s = np.sort(x, 0)
        lo = np.take_along_axis(s, np.maximum(third - 1, 0)[None], 0)[0]; hi = np.take_along_axis(s, np.maximum(c - third - 1, 0)[None], 0)[0]
        z = np.where(x <= lo, 0, np.where(x > hi, 1, -1)); z[:, c < 9] = -1; z[~np.isfinite(x)] = -1; lab[k] = z
    w = np.where((yy == y) & (nn < len(a)))[0]; q[w] = lab[nn[w], ii[w], jj[w]]; tx[w] = a[nn[w], ii[w], jj[w]]
d['q'] = q; d['tx'] = tx
r = d.groupby(['i', 'j', 'm']).tx.mean().groupby(level=[0, 1]).rank(ascending=False); d = d.merge(r[r <= 4].rename('r').reset_index()[['i', 'j', 'm']], on=['i', 'j', 'm'])   # four warmest months
d = d[(d.q >= 0) & (d.s != 0) & (d.s != 43200)].sample(frac=1, random_state=1); d = d[d.groupby(['ob', 'dia', 'g']).cumcount() < 3]
d['mid'] = ((d.s >= 39600) & (d.s < 61200)).astype(int); d['bl'] = (d.i // 10) * 100 + d.j // 10
d.to_parquet(DATA + '/second_check.parquet'); print(len(d), 'photos'); rng = np.random.default_rng(1); ROWS = []

def result(keys, name):
    T = d.groupby(keys + ['bl', 'g', 'q']).mid.agg(['sum', 'size']).unstack('q', fill_value=0)
    a = T['sum'][1]; b = T['size'][1] - a; c = T['sum'][0]; e = T['size'][0] - c; N = a + b + c + e
    o = pd.DataFrame({'R': a * e / N, 'S': b * c / N}).groupby(level=['bl', 'g']).sum().unstack('g', fill_value=0); R, S = o['R'].fillna(0), o['S'].fillna(0); n = len(R)
    f = lambda k: np.log(R.iloc[k].sum() / S.iloc[k].sum()); v = f(np.arange(n)); B = pd.DataFrame([f(rng.integers(0, n, n)) for _ in range(500)])
    for g in NAME: lo, hi = np.exp((B[g] - B[7]).quantile([.025, .975])); ROWS.append(dict(comparison=name, group=NAME[g], odds_ratio=np.exp(v[g] - v[7]), lo=lo, hi=hi))
result(['i', 'j', 'y', 'm'], 'same place and month'); result(['ob', 'i', 'j', 'm'], 'same person, place and month')
F = pd.DataFrame(ROWS).round(3); F.to_csv(OUT + '/second_check_world.csv', index=False); print(F.to_string())
