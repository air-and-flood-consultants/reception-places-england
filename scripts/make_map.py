"""Write docs/index.html, the demo page.

    python scripts/make_map.py
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from page import bars, render, table  # noqa: E402
from reception_places import names as rules, tables, tool  # noqa: E402
from reception_places.model import SIMPLE  # noqa: E402

BIRTHS = ["#b35806", "#f1a340", "#fee0b6", "#d8daeb", "#998ec3", "#542788"]
BIRTH_STEPS = [-0.12, -0.06, 0.0, 0.06, 0.12]
BIRTH_WORDS = ["over 12% fewer", "6% to 12% fewer", "up to 6% fewer", "up to 6% more", "6% to 12% more", "over 12% more"]
WIDTH = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
WIDTH_STEPS = [0.3, 0.4, 0.5, 0.7]
WIDTH_WORDS = ["range under 30% of the school's average intake", "30% to 40%", "40% to 50%", "50% to 70%", "over 70%"]

JS = """
const BC=%(bc)s,WC=%(wc)s,BW=%(bw)s,WW=%(ww)s,Y0=2012,A=[2027,2028,2029];
const safe=v=>String(v).replace(/[<&"]/g,c=>({'<':'&lt;','&':'&amp;','"':'&quot;'}[c]));
const signed=v=>(v>0?'+':'')+v+'%%';
let layer='width';
const NOTE={width:'How wide the likely range for January 2029 is, against the average of the last three intakes at the school. A pale dot is a firmer answer. A dark one is a looser answer, most often because the school is small. Tap a school to see its range.',
births:'Births nearby: children born near the school who are the right age for reception in January 2029, against those who were for its last three intakes. This is about the area, not the school. In our test, moving a school\\'s average by half this change made the forecast %(half)s better, and moving it by all of it made it worse. More births do not promise a fuller school.'};
const colour=q=>q[5]===null?'#a9b0b8':layer==='births'?BC[q[7]]:WC[q[8]];
const word=q=>q[5]===null?safe(q[10]):'Likely in reception, January 2029: <b>'+q[5][4]+' to '+q[5][5]+'</b>, middle '+q[12][2]+'<br>January 2026: <b>'+last(q)+'</b><br>Births nearby for 2029: <b>'+signed(q[6])+'</b>';
const last=q=>q[4][q[4].length-1];
const dots=DATA.points.map(q=>L.circleMarker([q[1],q[0]],{radius:2.2,stroke:false,fillColor:colour(q),fillOpacity:.9}).bindTooltip(()=>'<b>'+safe(q[2])+'</b><br>'+safe(DATA.councils[q[3]])+'<br>'+word(q)).addTo(map));
const size=()=>{const z=map.getZoom(),r=z<8?2.2:z<11?3.5:z<13?5.5:8;dots.forEach(d=>d.setRadius(r))};map.on('zoomend',size);
const key=()=>{const c=layer==='births'?BC:WC,w=layer==='births'?BW:WW;document.getElementById('key').innerHTML=c.map((v,i)=>`<span><i style="background:${v}"></i>${w[i]}</span>`).join('')+'<span><i style="background:#a9b0b8"></i>no forecast</span>';document.getElementById('note').textContent=NOTE[layer]};key();
document.getElementById('layer').addEventListener('change',e=>{layer=e.target.value;dots.forEach((d,i)=>d.setStyle({fillColor:colour(DATA.points[i])}));key()});
const go=document.getElementById('go');
go.addEventListener('change',()=>{const p=DATA.points.filter(q=>q[3]===+go.value);if(go.value===''||!p.length)return;map.fitBounds(L.latLngBounds(p.map(q=>[q[1],q[0]])).pad(.05))});
const chart=q=>{const W=Math.max(270,Math.min(900,document.getElementById('one').clientWidth-36)),H=270,l=38,b=28,t=14,n=2029-Y0,h=q[4],f=q[5],all=h.filter(v=>v!==null).concat(f||[]),top=Math.max(10,Math.ceil(Math.max(...all)*1.12/10)*10);
const x=y=>l+(W-l-14)*(y-Y0)/n,y=v=>H-b-(H-b-t)*v/top;let s='';const gap=(W-l-14)/n,wide=Math.min(18,gap*.6),step=top<=40?10:top<=100?20:50;
for(let v=0;v<=top;v+=step)s+=`<line x1="${l}" x2="${W-14}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e5e8"/><text x="${l-6}" y="${y(v)+4}" text-anchor="end">${v}</text>`;
for(const v of gap<32?[2012,2016,2020,2023,2026,2029]:[2012,2014,2016,2018,2020,2022,2024,2026,2027,2028,2029])s+=`<text x="${x(v)}" y="${H-8}" text-anchor="middle">${v}</text>`;
if(f)A.forEach((a,i)=>{s+=`<rect x="${x(a)-wide/2}" width="${wide}" y="${y(f[2*i+1])}" height="${Math.max(2,y(f[2*i])-y(f[2*i+1]))}" rx="3" fill="#f47230" fill-opacity=".45"/>`;if(gap>=24||f[2*i+1]<100)s+=`<text x="${x(a)}" y="${y(f[2*i+1])-5}" text-anchor="middle" fill="#191919">${f[2*i+1]}</text><text x="${x(a)}" y="${Math.min(H-b-2,y(f[2*i])+13)}" text-anchor="middle" fill="#191919">${f[2*i]}</text>`});
let d='',on=false;h.forEach((v,i)=>{if(v===null){on=false;return}d+=(on?'L':'M')+x(Y0+i)+' '+y(v);on=true;s+=`<circle cx="${x(Y0+i)}" cy="${y(v)}" r="3" fill="#257de0"/>`});
return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Children in reception each January, and the likely range for 2027 to 2029" style="width:100%%;height:auto;font:12px system-ui;fill:#5c5c5c">${s}<path d="${d}" fill="none" stroke="#257de0" stroke-width="2"/></svg>`};
const show=i=>{const q=DATA.points[i],f=q[5],c=q[9],m=q[12];document.getElementById('one').innerHTML=`<b style="font-size:18px">${safe(q[2])}</b>, ${safe(DATA.councils[q[3]])}${q[11]?', '+safe(q[11]):''}<br>`+
(f?`Likely number in reception: <b>${f[0]} to ${f[1]}</b> in January 2027 (middle ${m[0]}), <b>${f[2]} to ${f[3]}</b> in 2028 (middle ${m[1]}) and <b>${f[4]} to ${f[5]}</b> in 2029 (middle ${m[2]}). About 1 in 5 schools falls outside its range.`:safe(q[10]))+chart(q)+(f?'<span style="color:var(--ink2)">Blue: children in reception each January. Orange: the likely range.</span><br>':'')+
(c.length?'<span style="color:var(--ink2)">What this method would have said three years before: '+c.map(v=>`January ${v[0]}, ${v[1]} to ${v[2]}, and ${v[3]} came`).join('; ')+'.</span>':'')};
dots.forEach((d,i)=>d.on('click',()=>{show(i);document.getElementById('one').scrollIntoView({behavior:'smooth',block:'nearest'})}));
const box=document.getElementById('find'),said=document.getElementById('found');
const RULES=%(rules)s,AREA=%(area)s,ONLY=%(only)s;
const apply=(v,r)=>r.reduce((t,[a,b])=>t.replace(new RegExp(a,'g'),b),v).replace(/ +/g,' ').trim();
const tidy=v=>apply(v.toLowerCase().normalize('NFKD').replace(/[\\u0300-\\u036f]/g,''),RULES);
const NAMES=DATA.points.map(q=>[tidy(q[2]),tidy(q[2]+' '+DATA.councils[q[3]]),q[11].toLowerCase().replace(' ','')]);
const TOWNS=DATA.councils.map(c=>apply(apply(tidy(c),AREA),ONLY));
const pick=i=>{const q=DATA.points[i];said.textContent='';map.setView([q[1],q[0]],14);show(i);document.getElementById('one').scrollIntoView({behavior:'smooth',block:'nearest'})};
const find=()=>{let w=apply(tidy(box.value),AREA);said.textContent='';if(!w){if(box.value.trim())said.textContent='Type the name of a school or a council, or a full postcode.';return}
if(/^[a-z]{1,2}\\d[a-z\\d]?$/.test(w)){said.textContent='That is only the first half of a postcode. Type all of it, such as SE1 6HR, or the name of a school.';return}
const pc=w.match(/\\b([a-z]{1,2}\\d[a-z\\d]?) ?(\\d[a-z]{2})\\b/),code=pc?pc[1]+pc[2]:'';if(pc)w=tidy(w.replace(pc[0],' '));
const all=(name,v)=>v.split(' ').every(a=>name.includes(a)),town=w?TOWNS.indexOf(apply(w,ONLY)):-1,of=i=>DATA.points[i][3]===town;
const look=v=>NAMES.flatMap((n,i)=>(!code||n[2]===code)&&(all(n[1],v)||of(i))?[i]:[]);
let hit=look(w);if(!hit.length&&w){const v=apply(w,ONLY);if(v&&v!==w){w=v;hit=look(w)}}
const rank=i=>{const n=NAMES[i];return n[0]===w||n[1]===w?0:n[0].startsWith(w)?1:of(i)?2:all(n[0],w)?3:4};
if(!hit.length){said.textContent=code?'No school in the table has that postcode'+(w?' and that name':'')+'. This looks up the postcodes of schools, not of homes.':'No school in the table matches. Try fewer words, or the full postcode of the school. It covers state primary and all-through schools in England.';return}
if(hit.length===1){pick(hit[0]);return}
hit.sort((a,b)=>rank(a)-rank(b)||a-b);const most=40;
said.innerHTML=`<p style="margin:0 0 6px">${hit.length.toLocaleString('en-GB')} schools match. Choose one${hit.length>most?', or type its council or postcode too. The first '+most+' are here':''}:</p><div style="max-height:220px;overflow:auto;background:var(--surface);border:1px solid var(--line);border-radius:8px">`+
hit.slice(0,most).map(i=>{const q=DATA.points[i];return `<button type="button" data-i="${i}" style="display:block;width:100%%;text-align:left;font:inherit;padding:8px 12px;border:0;border-bottom:1px solid var(--line);background:none;color:#1757ac;cursor:pointer">${safe(q[2])}, ${safe(DATA.councils[q[3]])}${q[11]?', '+safe(q[11]):''}</button>`}).join('')+'</div>'};
box.addEventListener('change',find);
said.addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(+b.dataset.i)});
"""


def main():
    m = json.loads((ROOT / "results/metrics.json").read_text())
    s = tool._listed(tables.schools()).sort_values(["name", "urn"])
    lon, lat = Transformer.from_crs(27700, 4326, always_xy=True).transform(s.e.to_numpy(), s.n.to_numpy())
    councils = sorted(s.council.unique())
    number = {c: i for i, c in enumerate(councils)}
    points = []
    for x, y, (_, r) in zip(lon, lat, s.iterrows()):
        why = tool._why_not(r)
        f = None if why else [int(r[f"{a}{k}"]) for k in tool.AHEAD for a in ("low", "high")]
        history = [None if np.isnan(r[f"r{k}"]) else round(float(r[f"r{k}"])) for k in tool.YEARS]
        change = None if why else float(r["births2029"]) - 1
        checked = [[k, int(r[f"waslow{k}"]), int(r[f"washigh{k}"]), round(float(r[f"r{k}"]))] for k in tool.CHECKED if np.isfinite(r[f"was{k}"]) and np.isfinite(r[f"r{k}"])]
        points.append([
            round(x, 4), round(y, 4), r["name"], number[r.council], history, f, None if why else round(change * 100),
            None if why else int(np.digitize(change, BIRTH_STEPS)), None if why else int(np.digitize((f[5] - f[4]) / r.average, WIDTH_STEPS)), checked, f"No forecast: {why}." if why else 0,
            r.postcode if isinstance(r.postcode, str) else "", None if why else [int(r[f"mid{k}"]) for k in tool.AHEAD],
        ])
    js = JS % {"rules": json.dumps(rules.NAME), "area": json.dumps(rules.COUNCIL), "only": json.dumps(rules.ONLY_COUNCIL),"bc": json.dumps(BIRTHS), "wc": json.dumps(WIDTH), "bw": json.dumps(BIRTH_WORDS), "ww": json.dumps(WIDTH_WORDS),
               "half": f"{m['gain_over_average_3_years']['mean3_half_births']['gain']:.0%}"}
    t, e, k = m["test_2023_to_2026"]["years_ahead_3"], m["england"], m["range"]
    pub = t[m["published"]]
    # short names, so that every bar also fits in one picture; the two weakest methods are in the words above the chart
    names = {
        "mean3_births": "Average, moved by births nearby", "last": SIMPLE["last"], "mean3": SIMPLE["mean3"], "half_half": "Half last year, half average",
        "mean3_half_births": "Average, half the births change", "middle": "The middle of the range", "line": "A weighted sum of all readings", "trees": "Machine learning (trees)",
    }
    order = sorted(names, key=lambda v: -t[v]["typical_error"])
    assert min(t[v]["typical_error"] for v in ("trend", "last_births")) > max(t[v]["typical_error"] for v in names)
    gain = m["gain_over_average_3_years"]["middle"]["gain"]
    show = [(names[v] + (" (published)" if v == m["published"] else ""), t[v]["typical_error"], v != m["published"]) for v in order]
    region = s.groupby("region")
    rows = [
        [r, f"{d[f'r{tool.LAST}'].sum():,.0f}", f"{d[f'r{tool.LAST}'].sum() / tables.schools().query('region == @r')['r2016'].sum() - 1:+.0%}", f"{m['births_for_2029_by_region'][r]:+.0%}",
         f"{m['by_region_3_years'][r]['typical_error']:.1f}", f"{m['by_region_3_years'][r]['inside']:.0%}"]
        for r, d in region
    ]
    born = e["births_behind_each_year_against_2026"]
    page = render(
        title="How many children will start at this primary school in the next three years?",
        lede=f"The likely number of children in reception at {e['schools_with_a_forecast']:,} state primary and all-through schools in England, up to January 2029, as a range. "
        "Each range is what became of 8 in 10 earlier schools like it. It does not know about new homes, changed places or closures, and it is no reason on its own to change a school."
        '</p><p class="lede" style="max-width:none;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center"><label>Find a school: <input id="find" type="search" placeholder="Name, council or full postcode" '
        'style="font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:6px;width:275px;max-width:100%"></label> '
        '<label>Go to a council: <select id="go" style="font:inherit;padding:6px;max-width:100%"><option value="">choose</option>'
        + "".join(f'<option value="{i}">{html.escape(c)}</option>' for i, c in enumerate(councils))
        + '</select></label> <label>Colour by: <select id="layer" style="font:inherit;padding:6px;max-width:100%"><option value="width">how wide the range is</option>'
        '<option value="births">births nearby, for January 2029</option></select></label></p><div id="found" role="status" style="margin:0 0 18px"></div><p hidden>',
        tiles=[
            (f"{k['years_ahead_3']['inside']:.0%}", "of real intakes from 2023 to 2026 fell inside the range given three years before"),
            (f"{pub['typical_error']:.1f} children", f"is how far the middle of the range was from the real intake, three years ahead. It read {pub['too_high_by']:.1f} too high on average"),
            (f"{e['change_since']:.0%}".replace("-", "−"), f"children in reception in January 2026 against the peak of {e['highest_year']}, in the schools counted here"),
        ],
        data={"points": points, "councils": councils},
        map_js=js,
        legend_html='<div class="legend" id="key"></div><p class="lede" id="note" style="margin-top:8px"></p>',
        body='<h2>One school</h2><div class="bars" id="one">Tap a school on the map, or find it by name, to see its intakes since 2012, its likely range and what this method would have said before.</div>'
        "<h2>How far out is each method, three years ahead?</h2><p class=\"lede\">Typical error in children for each school, January 2023 to 2026. Shorter is better.</p>"
        + bars(show, top=max(v for _, v, _ in show), fmt="{:.1f}")
        + "<h2>Which method do we publish, and why?</h2><p class=\"lede\">Each forecast in the chart uses only what was known three years before. "
        f"The blue bar is the one we publish: the school's average, moved as earlier schools like it moved. It is the middle of the range, and {gain:.1%} better than the plain average. "
        f"Machine learning was {m['gain_over_best_simple_3_years']['trees']['gain']:.1%} better again. We had set 10% as the least that would make it worth having. "
        "The published method and the two that use half of something were added after the first results had been seen. "
        f"Not drawn, because they did worse: the school's own three-year trend, {t['trend']['typical_error']:.1f} children out, and last year's intake moved by births nearby, {t['last_births']['typical_error']:.1f}.</p>"
        + "<h2>Did the range hold?</h2><p class=\"lede\">Share of schools whose real intake fell inside the range given three years before. It was built to hold 80%.</p>"
        + table(["January", "Inside", "Fewer came", "More came", "Width of the range, children"],
                [[y, f"{v['inside']:.0%}", f"{v['below']:.0%}", f"{v['above']:.0%}", f"{v['typical_width']:.0f}"] for y, v in k["by_year_3_years"].items()])
        + "<h2>Does it work for schools of every size?</h2><p class=\"lede\">Three years ahead. For small schools chance matters more.</p>"
        + table(["Average intake", "Forecasts tested", "Out by, children", "As a share", "Inside the range"],
                [[v["average_intake"], f"{v['forecasts']:,}", f"{v['typical_error']:.1f}", f"{v['error_as_share']:.0%}", f"{v['inside']:.0%}"] for v in m["by_size_3_years"]])
        + "<h2>By region</h2><p class=\"lede\">Children in reception in January 2026 and the change since January 2016. Out by: typical error in children for each school, three years ahead. Births near schools for January 2029 against those behind the last three intakes. For England, births behind the intakes of January 2027, 2028 and 2029 are "
        + ", ".join(f"{born[y]:+.1%}" for y in ("2027", "2028")) + f" and {born['2029']:+.1%} against those behind January 2026.</p>"
        + table(["Region", "Children, 2026", "Since 2016", "Births for 2029", "Out by", "Inside range"], rows),
        footer="A forecast from open data of who will come if things go on as before, not the number of places a council must provide. Made in December 2026 from the count of January 2026. Contains Department for "
        "Education data and Office for National Statistics data, licensed under the Open Government Licence v3.0. Contains OS data &copy; Crown copyright and database right 2026. Built by Air &amp; Flood Consultants. Code: Apache 2.0.",
        centre=(52.9, -1.6),
        zoom=6,
    )
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/index.html").write_text(page, encoding="utf-8")
    print(f"docs/index.html {len(page) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
