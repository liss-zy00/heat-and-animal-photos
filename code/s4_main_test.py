"""Main test in the 42 regions, and the same comparison inside the same person."""
from common import *
D, C = regions(); X = {k: join(clean(d), label(C[k])) for k, d in D.items()}
P = {k: region(x, seed=k) for k, x in X.items()}; T = add_holm(table(P.values())); T.to_csv(OUT + '/main.csv', index=False); show(T, 'total_share', 'people_share', 'animals_share', 'animals_median_h')
pd.DataFrame([dict(cell=k, group=GROUPS[g], measure=c, effect=v[0][i], error=v[1][i], photos_cool=v[2][0], photos_hot=v[2][1])
    for k, p in P.items() for g, v in p.items() for i, c in enumerate(FIELDS)]).round(5).to_csv(OUT + '/by_region.csv', index=False)
print('hot minus cool days, degrees C:', np.mean([x[x.q == 1].tx.mean() - x[x.q == 0].tx.mean() for x in X.values() if len(x)]))
A = pd.concat([x.assign(cel=k) for k, x in X.items()])
for name, day in (('same_person', False), ('same_person_same_day', True)):
    t = same_person(A, day); t.to_csv(f'{OUT}/{name}.csv', index=False); print(name); show(t, 'difference_share')
