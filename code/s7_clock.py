"""Is the hour in the open copy the local clock time? Compares date and time fields of GBIF in four cities (July 2023)."""
import collections, time, requests
C = collections.Counter(); n = same = 0
for city, la, lo in (('Chicago', '41.6,42.2', '-88.2,-87.4'), ('London', '51.2,51.8', '-0.6,0.4'), ('Sydney', '-34.2,-33.4', '150.6,151.4'), ('Taipei', '24.7,25.2', '121.3,121.8')):
    for off in (0, 2100):
        j = requests.get('https://api.gbif.org/v1/occurrence/search', timeout=100, params=dict(datasetKey='50c9509d-22c7-4a22-a47d-8c48425ef4a7', year=2023, month=7, decimalLatitude=la, decimalLongitude=lo, limit=150, offset=off)).json()['results']
        for o in j:
            t, e = o.get('eventTime'), o.get('eventDate') or ''
            if t and 'T' in e: n += 1; same += e[11:16] == t[:5]; C[city, t[8:]] += 1
        time.sleep(2)
print(n, 'photos with a time,', same, 'equal'); print(sorted(C.items()))
