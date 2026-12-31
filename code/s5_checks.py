"""Checks of the method (injected shifts, random labels) and other choices of days, photos and control. Slow: about 20 minutes."""
from common import *
D, C = regions(); L = {k: clean(d) for k, d in D.items()}; X = {k: join(L[k], label(C[k])) for k in L}; ALL = []
KEEP = ['animals_share', 'difference_share', 'animals_median_h', 'difference_median_h']
def run(X, name, B=100, **k):
    t = table([region(x, B=B, seed=i, **k) for i, x in X.items()]); t.insert(0, 'check', name); ALL.append(t[t.measure.isin(KEEP)]); print(name, flush=True); show(t, 'animals_share', 'animals_median_h')
def relabel(**k): return {i: join(L[i], label(C[i], **k)) for i in L}
def select(f):
    o = {}
    for k, x in X.items():
        y = x[f(x.groupby('e').tx.transform('mean'))].copy()
        if len(y): y['st'] = pd.factorize(y.e)[0]; o[k] = y
    return o

for name in ('no injection', '30 minutes earlier', '5 points out of midday'):
    Y = {}
    for k, x in X.items():
        x = x.copy(); r = np.random.default_rng(int(k)); hot = (~x.g.isin([PLANT]) & (x.q == 1)).to_numpy()
        if name[0] == '3': x.loc[hot, 'b'] = (x.b[hot] - 3) % 144
        if name[0] == '5':
            for g in GROUPS:
                m = np.flatnonzero(((x.g == g) & (x.q == 1)).to_numpy()); w = m[(x.b.to_numpy()[m] >= 66) & (x.b.to_numpy()[m] < 102)]; n = min(len(w), round(.05 * len(m)))
                e = r.choice(w, n, replace=False); x.iloc[e, x.columns.get_loc('b')] = r.integers(36, 66, n)
        Y[k] = x
    run(Y, name, B=60)
run(X, 'blocks of 5 days', block=5); run(relabel(rainy=True), 'rainy days too'); run(relabel(sun=True), 'similar sunshine')
run(select(lambda t: t >= 28), 'months of 28 C or more'); run(select(lambda t: t < 24), 'months below 24 C')
run({i: join(clean(D[i], per_day=1), label(C[i])) for i in D}, 'one photo per person and day'); run(X, 'fungi and galls instead of plants', control=8)
run({k: x[x.dia >= (pd.Timestamp('2021-01-01') - EPOCH).days] for k, x in X.items()}, 'since 2021'); run(X, 'minimum on photos that enter', paired=True)
pd.concat(ALL).to_csv(OUT + '/checks.csv', index=False)

# added after the results were seen: the main test with other random draws of the photos kept per person
L2 = []
for z in range(20):
    t = add_holm(table([region(join(clean(d, draw=100 + z), label(C[k])), B=100, seed=int(k)) for k, d in D.items()])); t.insert(0, 'draw', z + 1); L2.append(t[t.p_holm.notna()])
pd.concat(L2).to_csv(OUT + '/other_draws.csv', index=False); print(pd.concat(L2).groupby(['group', 'measure'], sort=False).agg(mean=('m', 'mean'), lowest=('m', 'min'), highest=('m', 'max'), passes=('p_holm', lambda v: (v < .05).sum())).round(4).to_string(), flush=True)

# random labels: hot and cool are shuffled among the days of the month; the error of each region is the real one
err = pd.read_csv(OUT + '/by_region.csv').set_index(['cell', 'group', 'measure']).error.to_dict(); r = np.random.default_rng(9); N = {}
for z in range(200):
    P = []
    for k, x in X.items():
        if not len(x): continue
        u = x[['dia', 'st', 'q']].drop_duplicates('dia').copy(); u['q'] = u.groupby('st').q.transform(lambda v: r.permutation(v.to_numpy())); y = x.drop(columns='q').merge(u[['dia', 'q']], on='dia')
        P.append({g: (v[0], np.array([err.get((k, GROUPS[g], c), np.nan) for c in FIELDS]), v[2]) for g, v in region(y, B=0).items()})
    t = table(P)
    for q in t[t.measure.isin(KEEP)].itertuples(): N.setdefault((q.group, q.measure), []).append((q.m, q.p < .05))
F = pd.DataFrame([dict(group=k[0], measure=k[1], mean=np.mean([a for a, _ in v]), sd=np.std([a for a, _ in v]), false_positives=np.mean([b for _, b in v]), draws=len(v)) for k, v in N.items()])
F.to_csv(OUT + '/random_labels.csv', index=False); print(F.round(4).to_string())
