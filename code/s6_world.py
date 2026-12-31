"""The same test in the rest of the world: cells outside the 42 regions and away from Austin, grouped in blocks of 15 degrees."""
import sys
from common import *
R = pd.read_csv(OUT + '/regions.csv'); N = photos(count=True); c = np.flatnonzero(N >= 20)
la, lo = (c // 240) * CELL - 89.25, (c % 240) * CELL - 179.25; c = c[~np.isin(c, R.cell) & (km(la, lo, 30.27, -97.74) >= 200)]
T, Pr, Dd = [], [], []
for y in range(2016, 2026):
    t, p = np.load(f'{CPC}/tmax_{y}.npz')['x'], np.load(f'{CPC}/precip_{y}.npz')['x']; n = min(len(t), len(p)); T.append(t[:n]); Pr.append(p[:n]); Dd.append(np.arange(n) + (pd.Timestamp(y, 1, 1) - EPOCH).days)
T, Pr, Dd = map(np.concatenate, (T, Pr, Dd)); day = EPOCH + pd.to_timedelta(Dd, unit='D'); mm = day.month.to_numpy(); ym = day.year.to_numpy() * 12 + mm; L = []
for cel in c:
    t = T[:, cel // 240, cel % 240].astype(float); t[t < -900] = np.nan
    if np.isfinite(t).mean() < .7: continue
    p = Pr[:, cel // 240, cel % 240]; M = pd.Series(t).groupby(mm).mean().nlargest(4).index; k = np.isin(mm, M) & np.isfinite(t) & (p >= 0)
    x = pd.DataFrame(dict(dia=Dd[k], tx=t[k] / 10, pr=p[k] / 10, ym=ym[k])); x = x[x.pr < 1]
    g = x.groupby('ym').tx; rk = g.rank(pct=True, method='first'); x['q'] = np.where(rk > 2 / 3, 1, np.where(rk <= 1 / 3, 0, -1)); x = x[(g.transform('size') >= 9) & (x.q >= 0)]; x['cel'] = cel; L.append(x[['cel', 'dia', 'ym', 'q', 'tx']])
W = pd.concat(L); del T, Pr; d = photos(keys=W.cel.to_numpy('i8') * 100000 + W.dia.to_numpy()); d['bl'] = (d.cel // 240 // 10) * 100 + d.cel % 240 // 10; O = []
for _, e in d.groupby('bl'):
    n = e.groupby(['cel', 'dia']).size().rename('nn').reset_index(); n['ym'] = month_of(n.dia); m = n.groupby(['cel', 'ym']).nn.transform('median')
    O.append(thin(clock_filter(e.merge(n.loc[~((n.nn > 6 * m) & (n.nn > 100)), ['cel', 'dia']], on=['cel', 'dia']))))
x = pd.concat(O).merge(W, on=['cel', 'dia']); x['b'] = (x.s // 600).astype(int); print(len(x), 'photos', x.cel.nunique(), 'cells', x.bl.nunique(), 'blocks', flush=True); A = []
for name, paired in (('corrected', True), ('as planned', False)):
    P = []
    for bl, e in x.groupby('bl'):
        e = e.copy(); e['st'] = pd.factorize(e.cel.astype('i8') * 100000 + e.ym)[0]; e['dia'] = pd.factorize(e.cel.astype('i8') * 100000 + e.dia)[0]; p = region(e, B=200, seed=int(bl), paired=paired)
        if p: P.append(p)
    t = add_holm(table(P)); t.insert(0, 'version', name); A.append(t); print(name); show(t, 'people_share', 'animals_share')
pd.concat(A).to_csv(OUT + '/rest_of_world.csv', index=False)
t = same_person(x, B=500); t.to_csv(OUT + '/rest_of_world_same_person.csv', index=False); show(t, 'difference_share')
