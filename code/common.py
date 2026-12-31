"""Paths, groups and the statistics of the main test. Times are local clock times, days are counted from 1970-01-01."""
import glob, os
import numpy as np, pandas as pd
from scipy.stats import t as student
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.environ.get('HEAT_DATA', os.path.join(ROOT, 'data'))      # large downloads, not in the repository
PHOTOS, CPC, REGW = (os.path.join(DATA, k) for k in ('photos', 'cpc', 'region_weather'))
OUT, FIG = os.path.join(ROOT, 'results'), os.path.join(ROOT, 'figures')
for d in (DATA, OUT, FIG): os.makedirs(d, exist_ok=True)
EPOCH = pd.Timestamp('1970-01-01')
GROUPS = {1: 'reptiles', 2: 'butterflies', 3: 'bees', 4: 'dragonflies', 5: 'birds', 6: 'mammals', 8: 'fungi_galls'}
PLANT = 7                                                            # 0 = other, 9 = moths: never used
CELL = 1.5                                                           # degrees

def km(a, b, c, e):
    a, b, c, e = map(np.radians, (a, b, c, e))
    return 12742 * np.arcsin(np.sqrt(np.sin((a - c) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((b - e) / 2) ** 2))

def photos(cells=None, keys=None, count=False):
    """All photos (cells: only these cells; keys: only these cell*100000+day). count: photos per cell."""
    F = sorted(glob.glob(PHOTOS + '/*.parquet')); L = []; N = np.zeros(28800, 'i8')
    if keys is not None: keys = np.sort(keys)
    for f in F:
        d = pd.read_parquet(f); d = d[(d.g != 0) & (d.g != 9)]
        d['cel'] = np.floor((d.lat + 90) / CELL).clip(0, 119).astype('i4') * 240 + np.floor((d.lon + 180) / CELL).clip(0, 239).astype('i4')
        d = d.drop(columns=['lat', 'lon'])
        if count: N += np.bincount(d.cel, minlength=28800); continue
        if cells is not None: d = d[d.cel.isin(cells)]
        if keys is not None:
            k = d.cel.to_numpy('i8') * 100000 + d.dia.to_numpy(); i = np.searchsorted(keys, k).clip(0, len(keys) - 1); d = d[keys[i] == k]
        L.append(d)
    return N if count else pd.concat(L, ignore_index=True)

# ---------- statistics ----------
NB = 144                                                             # bins of 10 minutes
HOUR = np.r_[np.zeros(30, int), 1 + np.arange(17).repeat(6), np.zeros(12, int)]   # 1-hour bands from 5:00 to 22:00, night = 0
MID = np.zeros(NB, bool); MID[66:102] = True                         # 11:00 to 17:00
ORDER = np.r_[24:144, 0:24]                                          # for the median the day starts at 4:00
FIELDS = ['total_share', 'people_share', 'animals_share', 'difference_share', 'plants_share',
          'total_median_h', 'people_median_h', 'animals_median_h', 'difference_median_h', 'plants_median_h']

def median_hour(H):
    c = np.cumsum(H[ORDER]); T = c[-1]
    if T <= 0: return np.nan
    i = np.searchsorted(c, T / 2); p = c[i - 1] if i else 0.
    return 4 + (i + (T / 2 - p) / max(H[ORDER][i], 1e-12)) / 6

def hist(s, q, b, W, w, ns):
    """Hours on cool [0] and hot [1] days; every stratum s has weight w."""
    k = s * 2 + q; n = np.bincount(k, W, 2 * ns); f = np.where(n > 0, np.repeat(w, 2) / np.maximum(n, 1e-12), 0)
    H = np.bincount(q * NB + b, W * f[k], 2 * NB).reshape(2, NB)
    return H / np.maximum(H.sum(1, keepdims=True), 1e-12)

def weights(sa, qa, Wa, sp, qp, Wp, ns):
    a = np.bincount(sa * 2 + qa, Wa, 2 * ns).reshape(-1, 2); p = np.bincount(sp * 2 + qp, Wp, 2 * ns).reshape(-1, 2)
    M = np.c_[a, p]; ok = (M > 0).all(1); w = np.zeros(ns); w[ok] = 1 / (1 / M[ok]).sum(1)
    return w, (a[ok].sum(0), p[ok].sum(0))

def effect(A, P, WA, WP, ns):
    """A, P = (stratum, hot, bin) of the animal and of the plants. Returns FIELDS."""
    w, (na, n_p) = weights(A[0], A[1], WA, P[0], P[1], WP, ns)
    if w.sum() == 0: return np.full(10, np.nan)
    Ha, Hp = hist(*A, WA, w, ns), hist(*P, WP, w, ns)
    F = np.array([np.bincount(HOUR, Hp[i], 18) for i in (0, 1)])
    ratio = (F[1] + 1 / n_p[1]) / (F[0] + 1 / n_p[0])               # plants: hot / cool, hour by hour = the people
    E = Ha[0] * ratio[HOUR]; E /= E.sum(); o = []                    # the animal photos if only the people had changed
    for f in (lambda x: x[MID].sum() / x.sum(), median_hour):
        c, q, e, pc, pq = f(Ha[0]), f(Ha[1]), f(E), f(Hp[0]), f(Hp[1])
        o += [q - c, e - c, q - e, (q - c) - (pq - pc), pq - pc]
    return np.array(o)

def combine(y, se):
    """Random effects over regions (DerSimonian-Laird, Hartung-Knapp interval)."""
    y, se = np.asarray(y, float), np.asarray(se, float); k = np.isfinite(y) & np.isfinite(se) & (se > 0); y, v = y[k], se[k] ** 2; n = len(y)
    if n < 3: return dict(m=np.nan, lo=np.nan, hi=np.nan, p=np.nan, regions=n)
    w = 1 / v; m = (w * y).sum() / w.sum(); Q = (w * (y - m) ** 2).sum(); t2 = max(0, (Q - n + 1) / (w.sum() - (w ** 2).sum() / w.sum()))
    w = 1 / (v + t2); m = (w * y).sum() / w.sum(); s = np.sqrt(max(1, (w * (y - m) ** 2).sum() / (n - 1)) / w.sum()); c = student.ppf(.975, n - 1)
    return dict(m=m, lo=m - c * s, hi=m + c * s, p=2 * student.sf(abs(m / s), n - 1), regions=n)

def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); a = np.empty(len(p)); m = 0
    for i, j in enumerate(o): m = max(m, (len(p) - i) * p[j]); a[j] = min(1, m)
    return a

# ---------- hot and cool days, cleaning ----------
def label(c, rainy=False, sun=False):
    """c: time, tx, pr (sun). Hottest and coolest third of the dry days of each year and month."""
    c = c.copy(); t = pd.to_datetime(c.time); c['dia'] = (t - EPOCH).dt.days; c['ym'] = t.dt.year * 12 + t.dt.month; c = c[c.tx.notna()]
    if not rainy: c = c[c.pr < 1]
    c['e'] = c.ym * 2 + (c.sun > c.groupby('ym').sun.transform('median')) if sun else c.ym
    g = c.groupby('e').tx; c['rk'] = g.rank(pct=True, method='first'); c['nn'] = g.transform('size'); c = c[c.nn >= (6 if sun else 9)]
    c['q'] = np.where(c.rk > 2 / 3, 1, np.where(c.rk <= 1 / 3, 0, -1))
    return c.loc[c.q >= 0, ['dia', 'e', 'q', 'tx']]

def clock_filter(d):
    """Drops people with 5 or more plants of which over 30 % are at 22:30 to 4:30: their clock is probably wrong."""
    p = d[d.g == PLANT]; h = p.s / 3600; z = ((h >= 22.5) | (h < 4.5)).groupby(p.ob).agg(['size', 'mean'])
    return d[~d.ob.isin(z.index[(z['size'] >= 5) & (z['mean'] > .3)])]

def thin(d, per_day=5, per_place=200, draw=5):
    """Keeps few photos per person, drawn at random."""
    d = d.sample(frac=1, random_state=draw); d = d[d.groupby(['ob', 'dia', 'g']).cumcount() < per_day]
    return d[d.groupby(['ob', 'g']).cumcount() < per_place]

def month_of(days): return (EPOCH + pd.to_timedelta(np.asarray(days), unit='D')).strftime('%Y%m')

def clean(d, per_day=5, draw=5):
    d = clock_filter(d); n = d.groupby('dia').size(); m = n.groupby(pd.Series(month_of(n.index), index=n.index)).transform('median')
    return thin(d[~d.dia.isin(n.index[(n > 6 * m) & (n > 100)])], per_day, draw=draw)      # days of mass events are dropped

def join(d, c):
    x = d.merge(c, on='dia'); x['st'] = pd.factorize(x.e)[0]; x['b'] = (x.s // 600).astype(int); return x

def region(x, control=PLANT, B=300, block=1, seed=0, paired=False):
    """Effect and bootstrap error (whole days are redrawn) of every group with enough photos in one region."""
    o = {}
    if not len(x): return o
    ns = x.st.max() + 1; dd = pd.factorize(x.dia // block)[0]; nd = dd.max() + 1; r = np.random.default_rng(seed)
    S = {g: (x.g == g).to_numpy() for g in [*GROUPS, PLANT]}; V = {g: tuple(x[c].to_numpy()[m] for c in ('st', 'q', 'b')) for g, m in S.items()}
    D = {g: dd[m] for g, m in S.items()}; n = {g: np.bincount(V[g][1], minlength=2) for g in V}; one = {g: np.ones(len(V[g][0])) for g in V}
    use = [g for g in GROUPS if g != control and n[g].min() >= 40 and n[control].min() >= 100]
    if paired:                                                       # the minimum counts only photos that enter the comparison
        z = {g: weights(*V[g][:2], one[g], *V[control][:2], one[control], ns)[1] for g in use}
        use = [g for g in use if z[g][0].min() >= 40 and z[g][1].min() >= 100]
    if not use: return o
    W = [np.bincount(r.integers(0, nd, nd), minlength=nd).astype(float) for _ in range(B)]
    for g in use:
        b = np.array([effect(V[g], V[control], w[D[g]], w[D[control]], ns) for w in W]) if B else np.zeros((1, 10))
        o[g] = (effect(V[g], V[control], one[g], one[control], ns), np.nanstd(b, 0), n[g])
    return o

def table(P):
    return pd.DataFrame([dict(group=GROUPS[g], measure=c, **combine([p[g][0][i] for p in P if g in p], [p[g][1][i] for p in P if g in p]),
        photos=int(sum(p[g][2].sum() for p in P if g in p))) for g in GROUPS for i, c in enumerate(FIELDS)])

def add_holm(T):
    k = T.measure.isin(['animals_share', 'animals_median_h']) & (T.group != 'fungi_galls'); T.loc[k, 'p_holm'] = holm(T.p[k].fillna(1)); return T

def same_person(X, same_day=False, B=1000, seed=3):
    """Only people who photographed the animal and plants on hot and on cool days of the same calendar month and place. People are redrawn."""
    x = X.copy(); x['mo'] = (EPOCH + pd.to_timedelta(x.dia, unit='D')).dt.month; x['pp'] = pd.factorize(x.ob)[0]; r = np.random.default_rng(seed); L = []
    for g in GROUPS:
        y = x[x.g.isin([g, PLANT])]
        if same_day: y = y[y.groupby(['cel', 'ob', 'dia']).g.transform('nunique') == 2]
        y = y.assign(st=pd.factorize(y.cel.astype(str) + '_' + y.pp.astype(str) + '_' + y.mo.astype(str))[0])
        c = pd.DataFrame(dict(st=y.st, k=y.q * 2 + (y.g == g))).drop_duplicates().groupby('st').size(); y = y[y.st.isin(c.index[c == 4])]
        if y.ob.nunique() < 10: continue
        y = y.assign(st=pd.factorize(y.st)[0]); p = pd.factorize(y.pp)[0]; n = p.max() + 1; a = (y.g == g).to_numpy(); ns = y.st.max() + 1
        v = [y[c].to_numpy() for c in ('st', 'q', 'b')]; A, Q = tuple(z[a] for z in v), tuple(z[~a] for z in v)
        e = effect(A, Q, np.ones(a.sum()), np.ones((~a).sum()), ns); b = []
        for _ in range(B): w = np.bincount(r.integers(0, n, n), minlength=n).astype(float); b.append(effect(A, Q, w[p[a]], w[p[~a]], ns))
        lo, hi = np.nanpercentile(np.array(b), [2.5, 97.5], axis=0)
        L += [dict(group=GROUPS[g], measure=c, m=e[i], lo=lo[i], hi=hi[i], people=n, photos=int(a.sum())) for i, c in enumerate(FIELDS)]
    return pd.DataFrame(L)

def regions():
    """Photos and weather of the 42 regions."""
    R = pd.read_csv(OUT + '/regions.csv'); C = {r: pd.read_csv(f'{REGW}/{r}.csv').set_axis(['time', 'tx', 'pr', 'cloud', 'sun'], axis=1) for r in R.cell}
    return {k: v for k, v in photos(cells=set(R.cell)).groupby('cel')}, C

def show(T, *m):
    print(T[T.measure.isin(m)].round(4).to_string(index=False), flush=True)
