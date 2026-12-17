"""Build School Universe static data from the CBSE merged CSV.
Usage: python3 -I make_data.py <input.csv> <out_site_dir>
Never writes Principal name/phone/email.
"""
import csv, json, math, os, re, sys, statistics
from collections import defaultdict

src, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, 'data', 's'), exist_ok=True)

rows = list(csv.DictReader(open(src, encoding='utf-8-sig', newline='')))
N = len(rows)

def clean(s):
    return re.sub(r'\s+', ' ', (s or '').strip())

def num(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def in_india(lat, lng):
    return 6.0 <= lat <= 37.6 and 68.0 <= lng <= 97.5

def hav(a, b, c, d):
    p = math.pi / 180
    x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))

CAT = {
    'INDEPENDENT': 'Private', 'GOVT': 'Government', 'GOVT AIDED': 'Govt aided',
    'AIDED FROM OTHER SOURCE/CTSA': 'Govt aided', 'KVS': 'Kendriya Vidyalaya', 'KV': 'Kendriya Vidyalaya',
    'JNV': 'Navodaya (JNV)', 'EMRS': 'Eklavya (EMRS)', 'SAINIK': 'Government', 'STSS': 'Government',
    'RAILWAY': 'Government', '': 'Not listed',
}

# --- pass 1: raw coords, fix swapped lat/lng
geo = []
stats = defaultdict(int)
for r in rows:
    lat, lng = num(r['latitude']), num(r['longitude'])
    india = clean(r['country']).lower() == 'india'
    q = 0
    if lat is not None and lng is not None:
        if india:
            if in_india(lat, lng):
                q = 1
            elif in_india(lng, lat):
                lat, lng, q = lng, lat, 2
        else:
            # foreign school: coords inside India are wrong
            q = 0 if in_india(lat, lng) or (lat == 0 and lng == 0) else 1
    geo.append([lat, lng, q] if q else [None, None, 0])

# --- pass 2: district check (coords far from their district's centre are wrong)
dist_pts = defaultdict(list)
for r, g in zip(rows, geo):
    if g[2]:
        dist_pts[(clean(r['state']), clean(r['district']))].append((g[0], g[1]))
centre = {}
for k, pts in dist_pts.items():
    if len(pts) >= 3:
        centre[k] = (statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts))
LIMIT_KM = 150
for r, g in zip(rows, geo):
    k = (clean(r['state']), clean(r['district']))
    if clean(r['country']).lower() != 'india':
        continue
    c = centre.get(k)
    if g[2] and c and hav(g[0], g[1], c[0], c[1]) > LIMIT_KM:
        stats['far_from_district'] += 1
        g[:] = [None, None, 0]
    if not g[2] and c:
        g[:] = [c[0], c[1], 3]  # approximate: district centre

for g in geo:
    stats[{0: 'none', 1: 'ok', 2: 'swapped_fixed', 3: 'district_centre'}[g[2]]] += 1

# --- lookup tables
def table(vals):
    u = sorted(set(vals))
    return u, {v: i for i, v in enumerate(u)}

states, si = table(clean(r['state']) or 'Outside India' for r in rows)
dists, di = table(clean(r['district']) or clean(r['country']) for r in rows)
cats, ci = table(CAT.get(clean(r['school_type']).upper(), 'Other') for r in rows)
levels, li = table(clean(r['level']) or 'Not listed' for r in rows)
mediums, mi = table(clean(r['medium']).title() or 'Not listed' for r in rows)
genders, gi = table(clean(r['gender']).title() or 'Not listed' for r in rows)

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

index_lines, details = [], defaultdict(dict)
for r, g in zip(rows, geo):
    st = clean(r['state']) or 'Outside India'
    di_name = clean(r['district']) or clean(r['country'])
    rec = [
        clean(r['affiliation_no']), clean(r['name']), si[st], di[di_name], clean(r['pincode']),
        round(g[0], 4) if g[0] is not None else None, round(g[1], 4) if g[1] is not None else None, g[2],
        ci[CAT.get(clean(r['school_type']).upper(), 'Other')], li[clean(r['level']) or 'Not listed'],
        mi[clean(r['medium']).title() or 'Not listed'], gi[clean(r['gender']).title() or 'Not listed'],
    ]
    index_lines.append(json.dumps(rec, ensure_ascii=False, separators=(',', ':')))
    details[slug(st)][rec[0]] = {
        'code': clean(r['school_code']), 'address': clean(r['address']), 'country': clean(r['country']),
        'type': clean(r['school_type']), 'trust': clean(r['managing_trust']), 'founded': clean(r['year_founded']),
        'aff_from': clean(r['affiliated_from']), 'aff_to': clean(r['affiliated_to']),
        'website': clean(r['website']), 'phone': clean(r['School Phone']), 'email': clean(r['School Email']),
        'source': clean(r['source_url']), 'captured': clean(r['captured_on']), 'pin_src': clean(r['pincode_source']),
    }

meta = {
    'total': N, 'states': states, 'state_files': [slug(s) for s in states], 'districts': dists,
    'categories': cats, 'levels': levels, 'mediums': mediums, 'genders': genders, 'geo': dict(stats),
    'fields': ['id', 'name', 'state', 'district', 'pincode', 'lat', 'lng', 'geo', 'category', 'level', 'medium', 'gender'],
    'note': 'Source: CBSE SARAS export (captured 25-08-2026). Principal personal details removed.',
}
with open(os.path.join(out, 'data', 'meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(out, 'data', 'schools.json'), 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(index_lines) + '\n]\n')
for s, d in details.items():
    with open(os.path.join(out, 'data', 's', s + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))

# clean master CSV (no principal columns) for the repo
drop = {'Principal Name', 'Principal Phone', 'Principal Email'}
cols = [c for c in rows[0].keys() if c not in drop] + ['geo_quality']
with open(os.path.join(out, 'data', 'schools_master.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(cols)
    names = {0: 'missing', 1: 'ok', 2: 'swapped_fixed', 3: 'district_centre'}
    for r, g in zip(rows, geo):
        vals = [r[c] for c in cols[:-3]]
        vals += ['' if g[0] is None else round(g[0], 4), '' if g[1] is None else round(g[1], 4), names[g[2]]]
        w.writerow(vals)

print(json.dumps({'rows': N, 'geo': stats, 'states': len(states), 'districts': len(dists), 'cats': cats}, default=dict))
