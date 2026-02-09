#!/usr/bin/env python3
"""Generate Parteienvergleich HTML visualization from BW 2026 Wahl-O-Mat data."""

import csv

BASE = '/home/tim/Projekte/wahlomat_bw_2026'
OUT = '/home/tim/Projekte/wahlomat_bw_2026/visualisierungen'


def load_data():
    parties = {}
    with open(f'{BASE}/id_name_und_beschreibung_aller_parteien.csv', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';', quotechar='"')
        for row in reader:
            parties[int(row['parteien_id'])] = row['name_kurz'].strip('"')

    theses = {}
    with open(f'{BASE}/thesenkatalog.csv', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';', quotechar='"')
        for row in reader:
            theses[int(row['thesen_id'])] = {
                'thema': row['thema'].strip('"'),
                'these': row['these'].strip('"'),
            }

    positions = {}
    with open(f'{BASE}/positionen_der_parteien_in_ziffern.csv', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';', quotechar='"')
        for row in reader:
            tid = int(row['thesen_id'])
            pid = int(row['parteien_id'])
            pos = int(row['parteien_positionen'])
            if tid not in positions:
                positions[tid] = {}
            positions[tid][pid] = pos

    return parties, theses, positions


def escape(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


# Shared party colors used across all visualizations
PARTY_COLORS = {
    'GRÜNE': ('#64A12D', '#fff'), 'CDU': ('#000', '#fff'),
    'SPD': ('#E3000F', '#fff'), 'FDP': ('#FFED00', '#333'),
    'AfD': ('#009EE0', '#fff'), 'Die Linke': ('#BE3075', '#fff'),
    'FREIE WÄHLER': ('#FF8800', '#fff'), 'Die PARTEI': ('#B5152B', '#fff'),
    'dieBasis': ('#E0A030', '#fff'), 'KlimalisteBW': ('#00A650', '#fff'),
    'ÖDP': ('#F58220', '#fff'), 'Volt': ('#502379', '#fff'),
    'Bündnis C': ('#003B80', '#fff'), 'PdH': ('#00B4D8', '#fff'),
    'Verjüngungsforschung': ('#778', '#fff'), 'BSW': ('#8B1A4A', '#fff'),
    'Die Gerechtigkeitspartei': ('#D4A843', '#fff'),
    'PDR': ('#6B8E23', '#fff'), 'PdF': ('#4169E1', '#fff'),
    'Tierschutzpartei': ('#006400', '#fff'), 'WerteUnion': ('#1B3A5C', '#fff'),
}


def get_party_colors(name):
    return PARTY_COLORS.get(name, ('#6b7280', '#fff'))


def cityblock_agreement(positions, pid_a, pid_b, thesis_ids):
    """Cityblock similarity: 1=same, 0.5=one neutral, 0=opposite."""
    score = 0.0
    for tid in thesis_ids:
        a = positions.get(tid, {}).get(pid_a, 0)
        b = positions.get(tid, {}).get(pid_b, 0)
        if a == b:
            score += 1.0
        elif a == 0 or b == 0:
            score += 0.5
        # else: opposite (1 vs -1) → 0
    return round(score / len(thesis_ids) * 100)


def generate_parteienvergleich(parties, theses, positions):
    party_ids = sorted(parties.keys())
    thesis_ids = sorted(theses.keys())


    def icon_html(val):
        if val == 1:
            return '<div class="ic ic-y"><svg viewBox="0 0 24 24"><path fill="#fff" d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg></div>'
        elif val == -1:
            return '<div class="ic ic-n"><svg viewBox="0 0 24 24"><path fill="#fff" d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div>'
        else:
            return '<div class="ic ic-m"><svg viewBox="0 0 24 24"><path fill="#fff" d="M5 11h14v2H5z"/></svg></div>'

    rows = ''
    for tid in thesis_ids:
        cells = ''
        for pid in party_ids:
            val = positions.get(tid, {}).get(pid, 0)
            cells += f'<td class="pc" data-p="{pid}">{icon_html(val)}</td>'
        rows += f'<tr><td class="tc">{escape(theses[tid]["these"])}</td>{cells}</tr>\n'

    headers = ''
    for pid in party_ids:
        bg, fg = get_party_colors(parties[pid])
        headers += (
            f'<th class="ph" data-p="{pid}">'
            f'<span class="badge" style="background:{bg};color:{fg}">'
            f'{escape(parties[pid])}</span></th>'
        )

    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BW 2026 – React Style</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{box-sizing:border-box}}
html,body{{height:100%;margin:0;overflow:hidden}}
body{{
  font-family:'Source Sans 3','Source Sans Pro',system-ui,sans-serif;
  background:#fafaf9;color:#1a1a1a;
  display:flex;flex-direction:column;
}}
/* --- fixed top bar --- */
.topbar{{
  flex-shrink:0;
  padding:24px 24px 0;
  background:#fafaf9;
}}
h1{{font-size:28px;font-weight:700;margin:0 0 4px;letter-spacing:-.02em}}
.sub{{font-size:15px;color:#6b7280;margin:0 0 16px}}
.legend{{
  display:flex;gap:20px;flex-wrap:wrap;font-size:13px;color:#6b7280;
  margin-bottom:16px;
}}
.legend-i{{display:flex;align-items:center;gap:6px}}
.legend-i .ic{{width:24px;height:24px}}
.legend-i .ic svg{{width:14px;height:14px}}
/* --- card fills remaining space --- */
.card{{
  flex:1;min-height:0;
  margin:0 24px 8px;
  background:#fff;border-radius:12px;border:1px solid #e5e5e5;
  box-shadow:0 1px 3px rgba(0,0,0,.04);
  display:flex;flex-direction:column;overflow:hidden;
}}
.scroll{{
  flex:1;min-height:0;
  overflow:auto;-webkit-overflow-scrolling:touch;
}}
.scroll::-webkit-scrollbar{{width:10px;height:10px}}
.scroll::-webkit-scrollbar-track{{background:#f0efef;border-radius:5px}}
.scroll::-webkit-scrollbar-thumb{{background:#c0bfbf;border-radius:5px}}
.scroll::-webkit-scrollbar-thumb:hover{{background:#a0a0a0}}
table{{width:100%;border-collapse:collapse;text-align:left;min-width:1100px}}
thead{{position:sticky;top:0;z-index:4}}
thead tr{{background:#f5f5f4;border-bottom:2px solid #e5e5e5}}
th{{
  padding:14px 8px;font-weight:600;font-size:13px;color:#374151;
  text-transform:uppercase;letter-spacing:.06em;text-align:center;
  white-space:nowrap;transition:background .15s;
  background:#f5f5f4;
}}
th:first-child{{
  text-align:left;padding-left:20px;width:340px;min-width:280px;
  position:sticky;left:0;background:#f5f5f4;z-index:5;
}}
.ph{{width:70px;border-left:2px dashed #e0e0e0}}
.ph.hl{{background:rgba(0,0,0,.04)}}
.badge{{
  display:inline-block;padding:2px 8px;border-radius:4px;
  font-size:11px;font-weight:700;white-space:nowrap;
}}
td{{
  padding:14px 8px;vertical-align:middle;
  border-bottom:1px solid #f0f0ef;transition:background .12s;
}}
.tc{{
  padding:14px 20px;font-size:14px;line-height:1.5;color:#1f2937;
  position:sticky;left:0;background:#fff;z-index:1;
}}
.pc{{text-align:center;border-left:2px dashed #e0e0e0}}
.pc.hl{{background:rgba(0,0,0,.02)}}
tr:hover td{{background:#fafaf9}}
tr:hover td.tc{{background:#fafaf9}}
.ic{{
  display:inline-flex;align-items:center;justify-content:center;
  width:32px;height:32px;border-radius:50%;
}}
.ic svg{{width:18px;height:18px}}
.ic-y{{background:#16a34a}}
.ic-n{{background:#dc2626}}
.ic-m{{background:#f59e0b}}
.foot{{
  padding:6px 20px;font-size:11px;
  color:#bbb;text-align:center;border:none;
}}
</style>
</head>
<body>
<div class="topbar">
  <h1>Parteienvergleich</h1>
  <p class="sub">Landtagswahl Baden-W&uuml;rttemberg 2026 &middot; {len(party_ids)} Parteien &middot; {len(thesis_ids)} Thesen</p>
  <div class="legend">
    <div class="legend-i"><div class="ic ic-y"><svg viewBox="0 0 24 24"><path fill="#fff" d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg></div> Zustimmung</div>
    <div class="legend-i"><div class="ic ic-n"><svg viewBox="0 0 24 24"><path fill="#fff" d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div> Ablehnung</div>
    <div class="legend-i"><div class="ic ic-m"><svg viewBox="0 0 24 24"><path fill="#fff" d="M5 11h14v2H5z"/></svg></div> Neutral</div>
  </div>
</div>
<div class="card">
  <div class="scroll">
    <table>
      <thead><tr><th>These</th>{headers}</tr></thead>
      <tbody>
{rows}
      <tr><td class="foot" colspan="{len(party_ids) + 1}">Daten: Wahl-O-Mat / bpb &middot; Landtagswahl BW 8. M&auml;rz 2026</td></tr>
      </tbody>
    </table>
  </div>
</div>
<script>
// Column hover highlight
document.querySelectorAll('th.ph, td.pc').forEach(el => {{
  el.addEventListener('mouseenter', () => {{
    const p = el.dataset.p;
    document.querySelectorAll('[data-p="'+p+'"]').forEach(c => c.classList.add('hl'));
  }});
  el.addEventListener('mouseleave', () => {{
    document.querySelectorAll('.hl').forEach(c => c.classList.remove('hl'));
  }});
}});
</script>
</body>
</html>'''
    with open(f'{OUT}/parteienvergleich.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print('Wrote parteienvergleich.html')


def generate_uebereinstimmung(parties, theses, positions):
    party_ids = sorted(parties.keys())
    thesis_ids = sorted(theses.keys())
    n = len(party_ids)

    # Calculate full matrix
    matrix = {}
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            pid_a, pid_b = party_ids[i], party_ids[j]
            matrix[(pid_a, pid_b)] = cityblock_agreement(
                positions, pid_a, pid_b, thesis_ids)

    # Column parties = all except last; Row parties = all except first (triangular)
    col_ids = party_ids[:-1]
    row_ids = party_ids[1:]

    # Column headers with colored badges
    col_headers = ''
    for pid in col_ids:
        bg, fg = get_party_colors(parties[pid])
        col_headers += (
            f'<th class="ch"><span class="badge" '
            f'style="background:{bg};color:{fg}">'
            f'{escape(parties[pid])}</span></th>')

    # Data rows
    rows = ''
    for ri, rpid in enumerate(row_ids):
        bg, fg = get_party_colors(parties[rpid])
        rows += (f'<tr><th class="rh"><span class="badge" '
                 f'style="background:{bg};color:{fg}">'
                 f'{escape(parties[rpid])}</span></th>')
        for ci, cpid in enumerate(col_ids):
            if ci > ri:
                # Upper-right empty cells
                rows += '<td class="empty"></td>'
            else:
                val = matrix.get((rpid, cpid), 0)
                rows += f'<td class="cell" data-v="{val}">{val}&thinsp;%</td>'
        rows += '</tr>\n'

    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BW 2026 – Übereinstimmungsmatrix</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{box-sizing:border-box}}
html,body{{height:100%;margin:0;overflow:hidden}}
body{{
  font-family:'Source Sans 3','Source Sans Pro',system-ui,sans-serif;
  background:#fafaf9;color:#1a1a1a;
  display:flex;flex-direction:column;
}}
.topbar{{
  flex-shrink:0;
  padding:24px 24px 0;
  background:#fafaf9;
}}
h1{{font-size:28px;font-weight:700;margin:0 0 4px;letter-spacing:-.02em}}
.sub{{font-size:15px;color:#6b7280;margin:0 0 16px}}
.legend{{
  display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:#6b7280;
  margin-bottom:16px;align-items:center;
}}
.legend-swatch{{
  display:inline-block;width:18px;height:18px;border-radius:3px;
  vertical-align:middle;margin-right:4px;border:1px solid #e0e0e0;
}}
.card{{
  flex:1;min-height:0;
  margin:0 24px 8px;
  background:#fff;border-radius:12px;border:1px solid #e5e5e5;
  box-shadow:0 1px 3px rgba(0,0,0,.04);
  display:flex;flex-direction:column;overflow:hidden;
}}
.scroll{{
  flex:1;min-height:0;
  overflow:auto;-webkit-overflow-scrolling:touch;
}}
.scroll::-webkit-scrollbar{{width:10px;height:10px}}
.scroll::-webkit-scrollbar-track{{background:#f0efef;border-radius:5px}}
.scroll::-webkit-scrollbar-thumb{{background:#c0bfbf;border-radius:5px}}
.scroll::-webkit-scrollbar-thumb:hover{{background:#a0a0a0}}
table{{
  border-collapse:separate;border-spacing:0;
  margin:16px auto;
}}
th,td{{
  padding:10px 6px;text-align:center;vertical-align:middle;
  white-space:nowrap;
}}
.badge{{
  display:inline-block;padding:3px 10px;border-radius:4px;
  font-size:11px;font-weight:700;white-space:nowrap;
}}
thead{{position:sticky;top:0;z-index:4}}
thead th{{background:#f5f5f4}}
.corner{{position:sticky;left:0;z-index:5}}
.ch{{padding-bottom:12px;border-left:2px dashed #e0e0e0}}
.rh{{
  text-align:right;padding-right:12px;
  background:#f5f5f4;
  position:sticky;left:0;z-index:2;
}}
.cell{{
  font-weight:700;font-size:14px;
  font-variant-numeric:tabular-nums;
  min-width:62px;
  border-radius:4px;
  border:1px solid rgba(0,0,0,.04);
  border-left:2px dashed #e0e0e0;
  transition:transform .12s,box-shadow .12s;
  cursor:default;
}}
.empty{{border-left:2px dashed #e0e0e0}}
.cell:hover{{
  transform:scale(1.08);
  box-shadow:0 2px 8px rgba(0,0,0,.12);
  z-index:1;position:relative;
}}
.foot{{
  padding:6px 20px;font-size:11px;
  color:#bbb;text-align:center;
}}
</style>
</head>
<body>
<div class="topbar">
  <h1>Wer sich inhaltlich wirklich nahe steht</h1>
  <p class="sub">Prozentuale &Uuml;bereinstimmung der Antworten der {len(party_ids)} Parteien auf die {len(thesis_ids)} Wahl-O-Mat-Thesen (Cityblock).</p>
  <div class="legend">
    <span><span class="legend-swatch" style="background:#e8f5e9"></span>76&ndash;100&thinsp;%</span>
    <span><span class="legend-swatch" style="background:#c8e6c9"></span>51&ndash;75&thinsp;%</span>
    <span><span class="legend-swatch" style="background:#fff3e0"></span>26&ndash;50&thinsp;%</span>
    <span><span class="legend-swatch" style="background:#ffebee"></span>0&ndash;25&thinsp;%</span>
  </div>
</div>
<div class="card">
  <div class="scroll">
    <table>
      <thead><tr><th class="corner"></th>{col_headers}</tr></thead>
      <tbody>
{rows}
      </tbody>
    </table>
    <p class="foot">Daten: Wahl-O-Mat / bpb &middot; Landtagswahl BW 8. M&auml;rz 2026 &middot; Berechnung nach Cityblock-Methode</p>
  </div>
</div>
<script>
// Color cells by value
document.querySelectorAll('.cell').forEach(el => {{
  const v = parseInt(el.dataset.v);
  let bg, fg;
  if (v >= 76) {{ bg='#e8f5e9'; fg='#1b5e20'; }}
  else if (v >= 51) {{ bg='#c8e6c9'; fg='#2e7d32'; }}
  else if (v >= 26) {{ bg='#fff3e0'; fg='#e65100'; }}
  else {{ bg='#ffebee'; fg='#b71c1c'; }}
  el.style.background = bg;
  el.style.color = fg;
}});
</script>
</body>
</html>'''
    with open(f'{OUT}/uebereinstimmungsmatrix.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print('Wrote uebereinstimmungsmatrix.html')


def main():
    parties, theses, positions = load_data()
    print(f'Loaded {len(parties)} parties, {len(theses)} theses, '
          f'{sum(len(v) for v in positions.values())} positions')
    generate_parteienvergleich(parties, theses, positions)
    generate_uebereinstimmung(parties, theses, positions)
    print('Done!')


if __name__ == '__main__':
    main()
