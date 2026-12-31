"""Chooses the regions by number of photos only; the hour is never read. The list used in the test is results/regions.csv.
It was made with the first 100 files that had arrived, so this script can give a slightly different list. It writes to data/."""
import json, requests
from matplotlib.path import Path
from common import *
from s1_download_photos import files
MAP = DATA + '/countries.geojson'
if not os.path.exists(MAP): open(MAP, 'wb').write(requests.get('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson', timeout=60).content)
have = [p for k, _ in files() if os.path.exists(p := f'{PHOTOS}/{k[-6:]}.parquet')][:100]
d = pd.concat([pd.read_parquet(f, columns=['g', 'dia', 'lat', 'lon']) for f in have]); d = d[d.dia < (pd.Timestamp('2026-11-01') - EPOCH).days]
d['cell'] = np.floor((d.lat + 90) / CELL).clip(0, 119).astype(int) * 240 + np.floor((d.lon + 180) / CELL).clip(0, 239).astype(int)
c = d.groupby('cell').agg(n=('g', 'size'), lat=('lat', 'median'), lon=('lon', 'median')).sort_values('n', ascending=False).head(900)
G = []
for f in json.load(open(MAP, encoding='utf8'))['features']:
    P = f['geometry']['coordinates']; P = P if f['geometry']['type'] == 'MultiPolygon' else [P]; G.append((f['properties']['NAME'], f['properties']['CONTINENT'], [np.array(p[0]) for p in P]))
def country(la, lo):
    best = (1e9, '', '')
    for n, k, P in G:
        for p in P:
            if Path(p).contains_point((lo, la)): return n, k
            q = np.min(np.hypot((p[:, 0] - lo) * np.cos(np.radians(la)), p[:, 1] - la)); best = min(best, (q, n, k))
    return best[1:]
MOST = {'North America': 14, 'Europe': 10, 'Asia': 6, 'Oceania': 5, 'South America': 4, 'Africa': 3}; K, Q, R = {}, {}, []
for cell, r in c.iterrows():
    if km(r.lat, r.lon, 30.27, -97.74) < 200 or any(km(r.lat, r.lon, x['lat'], x['lon']) < 300 for x in R): continue      # Austin was the pilot
    p, k = country(r.lat, r.lon)
    if k not in MOST or K.get(k, 0) >= MOST[k] or Q.get(p, 0) >= (9 if k == 'North America' else 4 if p == 'Australia' else 3): continue
    if r.n * 1000 / len(have) < 3000: continue
    K[k] = K.get(k, 0) + 1; Q[p] = Q.get(p, 0) + 1; R.append(dict(cell=int(cell), lat=round(float(r.lat), 2), lon=round(float(r.lon), 2), country=p, continent=k, photos=int(r.n)))
    if len(R) == 42: break
R = pd.DataFrame(R); R.to_csv(DATA + '/regions_again.csv', index=False)
print(len(R), 'regions,', R.cell.isin(pd.read_csv(OUT + '/regions.csv').cell).sum(), 'of them in results/regions.csv')
