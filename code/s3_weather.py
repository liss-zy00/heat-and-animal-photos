"""Weather. Regions: Open-Meteo, the four warmest months. Rest of the world: CPC Global from NOAA PSL, averaged to cells of 1.5 degrees."""
import subprocess, time, warnings, requests, netCDF4
from common import *
warnings.simplefilter('ignore'); os.makedirs(REGW, exist_ok=True); os.makedirs(CPC, exist_ok=True)

def ask(la, lo, a, b, v):
    for i in range(12):
        try:
            r = requests.get('https://archive-api.open-meteo.com/v1/archive', timeout=90, params=dict(latitude=la, longitude=lo, start_date=a, end_date=b, daily=v, timezone='auto'))
            if r.ok: return pd.DataFrame(r.json()['daily'])
        except requests.RequestException: pass
        time.sleep(60 * (i + 1))
    raise SystemExit('gave up')

def region_weather(r):
    f = f'{REGW}/{r.cell}.csv'
    if os.path.exists(f): return
    m = pd.concat([ask(r.lat, r.lon, f'{y}-01-01', f'{y}-12-31', 'temperature_2m_max') for y in (2019, 2022)])
    M = sorted(int(x) for x in m.groupby(m.time.str[5:7]).temperature_2m_max.mean().nlargest(4).index); D, runs = [], []
    for x in M:
        if runs and x == runs[-1][-1] + 1: runs[-1].append(x)
        else: runs.append([x])
    for y in range(2016, 2027):
        for b in runs:
            if y == 2026 and b[0] > 10: continue
            end = min(pd.Timestamp(y, b[-1], 1) + pd.offsets.MonthEnd(0), pd.Timestamp(2026, 10, 31))
            D.append(ask(r.lat, r.lon, f'{y}-{b[0]:02d}-01', str(end.date()), 'temperature_2m_max,precipitation_sum,cloud_cover_mean,sunshine_duration')); time.sleep(.4)
    pd.concat(D).to_csv(f, index=False); print(r.country, M, flush=True)

def world_weather(y, v, folder):
    o, f = f'{CPC}/{v}_{y}.npz', f'{CPC}/{v}.{y}.nc'
    if os.path.exists(o): return
    for _ in range(60):
        if subprocess.run(['curl', '-s', '-f', '-C', '-', '-o', f, f'https://downloads.psl.noaa.gov/Datasets/cpc_global_{folder}/{v}.{y}.nc']).returncode == 0: break
        time.sleep(20)
    else: raise SystemExit('gave up')
    D = netCDF4.Dataset(f); lat, lon, n = D['lat'][:], D['lon'][:], D[v].shape[0]; S = np.full((n, 120, 240), -9999, 'i2')
    for t in range(n):
        a = np.ma.filled(D[v][t].astype('f4'), np.nan)
        if lat[0] > lat[-1]: a = a[::-1]
        if lon[0] >= 0: a = np.roll(a, 360, 1)
        m = np.nanmean(a.reshape(120, 3, 240, 3), axis=(1, 3)); k = np.isfinite(m) & (m > -500); S[t][k] = np.round(m[k] * 10)
    D.close(); np.savez_compressed(o, x=S); os.remove(f); print(o, flush=True)

if __name__ == '__main__':
    for r in pd.read_csv(OUT + '/regions.csv').itertuples(): region_weather(r)
    for y in range(2016, 2026): world_weather(y, 'tmax', 'temp'); world_weather(y, 'precip', 'precip')
