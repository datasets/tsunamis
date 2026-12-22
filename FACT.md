# Fact sheet (excluded from DataHub sync)

Probable or definite tsunamis only, unless said. Data retrieved 22 December 2026.

- Rows: 2,895 (1,112 definite, 594 probable, 630 questionable, 559 very doubtful; 1,189 = 41% questionable or worse); excluded 251 (214 erroneous, 37 seiche). NOAA total 3,146.
- 2004: 227,899 deaths; since 1900: 297,147, so 76.7%; all others 69,248. With doubtful events the total is 297,218, same share. Second: 2011, 18,423 (ratio 12.4).
- Highest: 524.6 m (1958), 481 m (2025), 250, 235, 200, 193, 170, 149.35, 125, 120 m; each cause includes a landslide. The highest without one is Santorini, about 1610 BC, 90 m. Deaths recorded in those ten: 5, 2,000 (Vajont), 13. 2004: 50.9 m.
- Cause: earthquake alone 1,221 of 1,706 (71.6%); any landslide or volcano 350 of the other 485 (72%).
- Started in Japan 303, USA 136, Indonesia 135.
- Total deaths differ: Haiti 2010 7 / 316,000. Same in both columns: 2004, 2011, Sulawesi 2018 (4,340).
- Sulawesi, 1,252 tsunami deaths: NOAA event 5689 comments, its reference 12479 (https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/events/5689/info).
- 2004 toll is dead and missing: NOAA event 2439 comments. Lituya Bay 1958 (event 1880): water splashed up the opposite shore; 2 of the 5 deaths were in the bay.

```
python3 - <<'P'
import csv, collections as C
R=list(csv.DictReader(open('data/events.csv'))); n=lambda x: float(x or 0)
print(len(R), C.Counter(r['validity'] for r in R))
V=[r for r in R if r['validity'] in ('Probable','Definite')]; M=[r for r in V if int(r['year'])>=1900]
D=sum(n(r['deaths']) for r in M); d=sorted(M,key=lambda r:-n(r['deaths'])); t=n(d[0]['deaths'])
print('since 1900', D, 'share 2004', t/D, 'others', D-t, 'ratio to second', t/n(d[1]['deaths']))
h=sorted(V,key=lambda r:-n(r['max_water_height_m']))[:14]
for r in h: print(r['year'], r['location'], r['max_water_height_m'], r['cause'], r['deaths'])
c=C.Counter(r['cause'] for r in V); print(len(V), c.most_common())
o=[r for r in V if r['cause']!='Earthquake']; print('landslide or volcano', sum('andslide' in r['cause'] or 'olcano' in r['cause'] for r in o), 'of', len(o))
print(C.Counter(r['country'] for r in V).most_common(4))
for r in R:
    if r['id'] in ('2439','5413','5689') or n(r['total_deaths'])==316000: print(r['year'], r['location'], r['deaths'], r['total_deaths'], r['max_water_height_m'])
X=list(csv.DictReader(open('data/excluded-entries.csv'))); print(len(X), C.Counter(r['validity'] for r in X), [ (r['year'],r['location'],r['deaths']) for r in X if n(r['deaths'])>1e5])
P
```
