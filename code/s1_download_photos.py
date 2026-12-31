"""Reads only the needed columns of iNaturalist from the open monthly copy of GBIF on Amazon S3 (about 7 GB of traffic, 0.7 GB kept).
Keeps CC0 and CC BY photos with a time. Observer names become scrambled numbers; the secret is deleted at the end."""
import csv, hashlib, hmac, io, re, secrets, sys, time
import pyarrow.parquet as pq, requests
from common import *
URL, SNAP = 'https://gbif-open-data-us-east-1.s3.amazonaws.com/', 'occurrence/2026-12-01/occurrence.parquet/'
INAT = '50c9509d-22c7-4a22-a47d-8c48425ef4a7'; S = requests.Session(); LIST = DATA + '/files.csv'; SECRET = DATA + '/secret.bin'
BUTTERFLY = {'Papilionidae', 'Pieridae', 'Nymphalidae', 'Lycaenidae', 'Riodinidae', 'Hesperiidae'}
BEE = {'Apidae', 'Halictidae', 'Megachilidae', 'Andrenidae', 'Colletidae', 'Melittidae', 'Stenotritidae'}
REPTILE = {'Reptilia', 'Squamata', 'Testudines', 'Crocodylia', 'Sphenodontia'}
COLS = ['datasetkey', 'kingdom', 'class', 'order', 'family', 'decimallatitude', 'decimallongitude', 'eventdate', 'license', 'recordedby']

def files():
    """Files 6500 to 7800, where iNaturalist sits, in random order; files with almost only iNaturalist first."""
    if not os.path.exists(LIST):
        L, tok = [], None
        while True:
            p = {'list-type': '2', 'prefix': SNAP}
            if tok: p['continuation-token'] = tok
            t = S.get(URL, params=p, timeout=60).text; L += re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)</Size>', t)
            m = re.search(r'<NextContinuationToken>(.*?)<', t)
            if not m: break
            tok = m[1]
        csv.writer(open(LIST, 'w', newline='')).writerows(L)
    L = [(k, int(n)) for k, n in csv.reader(open(LIST)) if 6500 <= int(k[-6:]) <= 7800 and int(n) > 1e6]
    np.random.default_rng(1).shuffle(L)
    return [(str(k), int(n)) for k, n in sorted(L, key=lambda x: not 17.0e6 < int(x[1]) < 18.5e6)]

def get(k, a, b):
    for i in range(8):
        try:
            r = S.get(URL + k, headers={'Range': f'bytes={a}-{b - 1}'}, timeout=60)
            if r.status_code == 206 and len(r.content) == b - a: return r.content
        except requests.RequestException as e: print(type(e).__name__, flush=True)
        time.sleep(5 * 2 ** i)
    raise SystemExit('gave up')

class Blocks(io.RawIOBase):
    """A file of which only some blocks were downloaded."""
    def __init__(s, n, bl): s.n, s.bl, s.p = n, bl, 0
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
    def read(s, n=-1):
        if n < 0: n = s.n - s.p
        for a, b in s.bl:
            if a <= s.p and s.p + n <= a + len(b): x = b[s.p - a:s.p - a + n]; s.p += n; return x
        raise IOError('block not downloaded')

def one(k, n, secret):
    t = min(n, 65536); f = get(k, n - t, n); size = int.from_bytes(f[-8:-4], 'little') + 8
    if size > t: f = get(k, n - size, n); t = size
    m = pq.ParquetFile(Blocks(n, [(n - t, f)])).metadata; R = []
    for g in range(m.num_row_groups):
        for c in range(m.num_columns):
            q = m.row_group(g).column(c)
            if q.path_in_schema.split('.')[0] in COLS:
                a = q.data_page_offset if q.dictionary_page_offset is None else min(q.dictionary_page_offset, q.data_page_offset); R.append([a, a + q.total_compressed_size])
    R.sort(); J = [R[0]]
    for a, b in R[1:]:
        if a - J[-1][1] < 60000: J[-1][1] = max(b, J[-1][1])
        else: J.append([a, b])
    d = pq.ParquetFile(Blocks(n, [(n - t, f)] + [(a, get(k, a, b)) for a, b in J])).read(columns=COLS).to_pandas()
    d = d[(d.datasetkey == INAT) & d.license.isin(['CC0_1_0', 'CC_BY_4_0'])]
    d = d[d.eventdate.notna() & d.decimallatitude.notna() & d.recordedby.notna()]; e = d.eventdate.dt.tz_localize(None)   # local clock time
    s = e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second
    ok = (s != 0) & (s != 43200) & (e.dt.year >= 2016); d, e, s = d[ok], e[ok], s[ok]          # exactly 0:00:00 and 12:00:00 are fillers
    g = np.zeros(len(d), 'i1'); o, fa, cl, kg = d['order'], d.family, d['class'], d.kingdom
    g[cl.isin(REPTILE)] = 1; g[fa.isin(BUTTERFLY)] = 2; g[fa.isin(BEE)] = 3; g[o == 'Odonata'] = 4; g[cl == 'Aves'] = 5; g[cl == 'Mammalia'] = 6
    g[kg == 'Plantae'] = 7; g[(kg == 'Fungi') | (fa == 'Cynipidae')] = 8; g[(o == 'Lepidoptera') & ~fa.isin(BUTTERFLY)] = 9
    name = lambda x: '|'.join(str(z['array_element'] if isinstance(z, dict) else z) for z in x).encode()
    ob = [int.from_bytes(hmac.new(secret, name(x), hashlib.sha256).digest()[:8], 'little', signed=True) for x in d.recordedby]
    return pd.DataFrame(dict(g=g, dia=(e - EPOCH).dt.days.astype('i4').to_numpy(), s=s.astype('i4').to_numpy(),
        lat=d.decimallatitude.astype('f4').to_numpy(), lon=d.decimallongitude.astype('f4').to_numpy(), ob=np.array(ob, 'i8')))

if __name__ == '__main__':
    os.makedirs(PHOTOS, exist_ok=True); L = files()
    if not os.path.exists(SECRET): open(SECRET, 'wb').write(secrets.token_bytes(32))
    secret = open(SECRET, 'rb').read()
    for i, (k, n) in enumerate(L):
        p = f'{PHOTOS}/{k[-6:]}.parquet'
        if os.path.exists(p): continue
        d = one(k, n, secret); d.to_parquet(p + '.tmp', index=False); os.replace(p + '.tmp', p); print(i + 1, len(L), len(d), flush=True); time.sleep(.5)
    os.remove(SECRET)
