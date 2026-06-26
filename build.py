#!/usr/bin/env python3
"""Build index.html: a GeoCities/Web-1.0 maximalist page whose backdrop is a
canvas of overlapping "hung" picture frames -- one per data standard (DataBoss).
Each frame centers its boss emblem; the zodiac Fighters fly in to attack from
beyond the frame edges (clipped to the pane), strike, and bounce back out.

Data mappings (the WORST-viz challenge):
  zodiac sign -> fighter archetype
  coffee      -> jitter (trembling amplitude)
  deep %      -> attack rate (cycle period ~ normed to 1 attack/min)
  meetings    -> fly-in speed (more meetings = slower)
  seniority   -> opacity (junior = transparent, C-suite = solid)
  magic-wand  -> which DataBoss / frame the fighter attacks
"""
import csv, json
from sprites import SPRITES        # zodiac archetype grids + palettes
from bosses import ART as BOSS_ART, P as BOSS_PAL  # data-standard boss emblems

# seniority rank (1 = junior .. 5 = C-suite); "Other" -> mid
LEVELS = {
    "Individual Contributor (early career / junior)": 1,
    "Individual Contributor (mid-level / senior)": 2,
    "Manager / Team Lead": 3,
    "Director / VP": 4,
    "C-Suite / Founder": 5,
}

# ---- archetypes -> JSON-able -----------------------------------------------
ARCH = {}
for sign, animal, pal, grid, face in SPRITES:
    ARCH[sign.lower()] = {
        "animal": animal,
        "face": face,
        "grid": grid,
        "palette": {ch: (list(c) if c else None) for ch, c in pal.items()},
    }

# ---- people ----------------------------------------------------------------
def num(s, default=0):
    s = (s or "").strip()
    try:
        return int(float(s))
    except ValueError:
        return default

def coffee_val(s):
    s = (s or "").strip()
    try:
        return int(float(s))
    except ValueError:
        l = s.lower()
        if "matcha" in l:
            return 4
        if "tea" in l:
            return 2
        return 1

# ---- classify the magic-wand essay -> the data standard under attack --------
# Ordered most-specific-first; first keyword hit wins. Deliberately blunt
# keyword matching (this is, after all, the WORST-viz challenge).
STANDARDS = [
    ("Prior Auth (X12 278)", ["x12 278", "278)", " 278", "prior auth", "prior authorization", "da vinci pas", " pas "]),
    ("X12 270/271 Eligibility", ["270/271", "270 ", " 271", "eligibility transaction"]),
    ("X12 837", ["837i", "837p", "837"]),
    ("X12 835 Remittance", ["835", "remittance", "carc", "rarc"]),
    ("X12 834", ["834"]),
    ("EDI 856", ["856"]),
    ("ICD-10", ["icd-10", "icd 10", "icd codes", "icd coding", "icd code", "icd /", "icd/"]),
    ("CPT / HCPCS", ["cpt", "hcpcs"]),
    ("SNOMED", ["snomed"]),
    ("OMOP", ["omop"]),
    ("HL7v2", ["hl7v2", "hl7 v2", "obx"]),
    ("DICOM", ["dicom"]),
    ("HIPAA", ["hipaa", "hippa"]),
    ("NPPES / NPI", ["nppes", "npi registry", "npi "]),
    ("RxNorm", ["rxnorm", "rxcui"]),
    ("eCQM / MIPS", ["ecqm", "clinical quality measure", "mips"]),
    ("HEDIS", ["hedis"]),
    ("360X", ["360x"]),
    ("Price Transparency (MRF)", ["mrf", "price transparency", "transparency"]),
    ("Place of Service / TOB", ["place of service", "type of bill", " pos ", " tob"]),
    ("Episode Grouping", ["episode", "grouper", "grouping"]),
    ("SDOH Data", ["sdoh", "social determinant"]),
    ("Provider Data / Directory", ["provider data", "provider directory", "ghost network", "service location"]),
    ("C-CDA", ["ccda", "c-cda"]),
    ("Clinical Notes", ["clinical note", "clinical notes", "clinician notes", "clinical documentation", "structured data for all clinical", "kill the clinical note"]),
    ("Appointment / Scheduling", ["appointment", "scheduling", "cancellation reason"]),
    ("Demographic / SOGI", ["demographic", "sogi", "race, ethnicity", "race/ethnicity", "gender identity", "assigned gender", "intersex"]),
    ("Date / Time Standard", ["timestamp", "yyyy-mm-dd", "utc", "date(s) of care", "dates to be", "date the patient"]),
    ("Risk Adjustment (HCC)", ["hcc", "risk-standardiz", "risk standardiz", "actuarial risk model"]),
    ("Patient Identity", ["patient id", "member number", "patient matching", "tsa precheck", "patient erd", "identity resolution"]),
    ("Medicaid Data", ["medicaid"]),
    ("USCDI", ["uscdi", "s-phr", "patient record manager"]),
    ("FHIR", ["fhir", "da vinci", "carin", "plan-net", "pdex", "$export", "us core", "interoperab"]),
    ("EHR Access / Epic", ["epic", "cerner", "information blocking", " ehr", "ehr ", " emr", "ehr database"]),
    ("HL7 (general)", ["hl7"]),
    ("Claims Data (generic)", ["claims data", "claim-level", "longitudinal claims", "encounter data", "claims"]),
    ("Undecided / 'All of them'", ["tbd", "n/a", "not sure", "all of them", "all of em", "don't have one", "dont have one"]),
]

def classify(essay):
    l = (essay or "").strip().lower()
    if not l:
        return "Undecided / 'All of them'"
    for label, kws in STANDARDS:
        if any(k in l for k in kws):
            return label
    return "Other / Misc Standard"

PEOPLE = []
with open("orig.csv") as f:
    for row in csv.DictReader(f):
        sign = row["[SYNTHETIC] Astrological sign"].strip().lower()
        if sign not in ARCH:
            continue
        PEOPLE.append({
            "sign": sign,
            "deep": num(row["[SYNTHETIC] % of workday that is deep work"]),
            "meet": num(row["[SYNTHETIC] Hours/week in meetings"]),
            "coffee": coffee_val(row["[SYNTHETIC] Cups of coffee/day"]),
            # company/title intentionally NOT embedded (unused by the viz, and
            # this page is published publicly) -- keep identifying fields out.
            "std": classify(row["Application: Magic-wand data standard change"]),
            "level": LEVELS.get(row["What best describes your current level?"].strip(), 2),
        })

from collections import Counter
dist = Counter(p["std"] for p in PEOPLE)
print(f"{len(PEOPLE)} people, {len(ARCH)} archetypes, {len(dist)} bosses")
for k, v in dist.most_common():
    print(f"  {v:3d}  {k}")

HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<title>~*~ ZODIAC DATABOSS DEATHMATCH '99 ~*~</title>
<style>
  @keyframes blink { 50% { opacity: 0 } }
  @keyframes mq { to { transform: translateX(-100%) } }
  @keyframes rainbow { 0%{filter:hue-rotate(0)} 100%{filter:hue-rotate(360deg)} }
  html,body{ margin:0; height:100%; overflow:hidden;
    background:#1d0033; font-family:"Comic Sans MS","Chalkboard SE",cursive; }
  #field{ position:fixed; inset:0; z-index:0; display:block; image-rendering:pixelated; }
  .chrome{ position:fixed; z-index:5; pointer-events:none; }

  /* floral neon header */
  #hdr{ top:0; left:0; right:0; height:96px; text-align:center;
    background:
      repeating-linear-gradient(90deg,#ff00cc 0 14px,#00ffff 14px 28px,#ffff00 28px 42px) ,
      #200; border-bottom:5px ridge #ff66ff;
    box-shadow:0 4px 14px #000; overflow:hidden; }
  #flowers{ font-size:30px; line-height:30px; letter-spacing:2px;
    text-shadow:0 0 4px #fff; animation:rainbow 6s linear infinite; }
  #title{ margin:0; font-family:"Impact","Arial Black",sans-serif; font-weight:900;
    font-size:40px; letter-spacing:2px; color:#fff;
    background:linear-gradient(#00ffff,#ff00ff 55%,#ffee00);
    -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;
    text-shadow:3px 3px 0 #0000ff, 5px 5px 0 #ff0099, 0 0 16px #00ffff; }
  #sub{ margin:0; color:#fffb00; font-weight:bold; font-size:13px; text-shadow:1px 1px 0 #c00; }

  /* scrolling marquee */
  #mq{ top:96px; left:0; right:0; background:#000; color:#0f0; font:bold 14px "Courier New",monospace;
    border-bottom:3px double #0f0; white-space:nowrap; overflow:hidden; padding:3px 0; }
  #mq span{ display:inline-block; padding-left:100%; animation:mq 26s linear infinite; }

  /* kitsch badges */
  .badge{ background:#000; border:3px outset #888; color:#fff; font-size:11px;
    padding:4px 7px; text-align:center; box-shadow:2px 2px 0 #000; }
  #b-uc{ bottom:10px; left:10px; background:#ffcc00; color:#000; border-color:#ff6600;
    font-weight:bold; transform:rotate(-4deg); }
  #b-net{ bottom:10px; right:10px; background:#000; color:#0ff; }
  #b-hits{ top:140px; right:12px; background:#003; color:#0f0;
    font-family:"Courier New",monospace; border:3px ridge #0f0; }
  #b-ring{ bottom:54px; right:10px; background:#202; color:#f0f; transform:rotate(3deg); }
  #b-mid{ top:140px; left:12px; background:#000; color:#ff0; transform:rotate(-3deg); }
  .blink{ animation:blink 1s steps(1) infinite; }
</style></head><body>
<canvas id="field"></canvas>

<div class="chrome" id="hdr">
  <div id="flowers">&#127802;&#127801;&#127803;&#127799;&#128144;&#127797;&#127804;&#127801;&#127802;&#127800;&#127797;&#127803;&#127799;&#128144;&#127802;&#127801;&#127804;&#127800;&#127797;&#127803;</div>
  <h1 id="title">&#10022; ZODIAC DATABOSS DEATHMATCH &#10022;</h1>
  <p id="sub">~*~ 97 brave analysts vs. __B__ undead Data Standards ~*~ &#128302; sign my guestbook! &#128302;</p>
</div>
<div class="chrome" id="mq"><span>&#9733;&#9733;&#9733; WELCOME 2 MY HOMEPAGE !!! &nbsp; this site is best viewed @ 800x600 in Netscape Navigator 4.0 &nbsp;|&nbsp; turn on ur MIDI &#127925; &nbsp;|&nbsp; the FIGHTERS attack their most-hated DATA STANDARD &nbsp;|&nbsp; coffee=jitter &nbsp; deepwork=attackrate &nbsp; meetings=speed &nbsp; seniority=opacity &nbsp;|&nbsp; NO ur the worst visualization &#9733;&#9733;&#9733; &nbsp;&nbsp;&nbsp;</span></div>

<div class="chrome badge" id="b-uc">&#128679; UNDER CONSTRUCTION &#128679;</div>
<div class="chrome badge" id="b-net">&#127760; Best viewed in <b class="blink">NETSCAPE</b></div>
<div class="chrome badge" id="b-hits">&#128293; total strikes: <span id="hits">0</span></div>
<div class="chrome badge" id="b-ring">&#9668; webring &#9658;</div>
<div class="chrome badge" id="b-mid">&#127925; midi: now playing</div>

<script>
const ARCH = __ARCH__;
const PEOPLE = __PEOPLE__;
const BOSS_ART = __BOSSART__;
const BOSS_PAL = __BOSSPAL__;

const cv = document.getElementById('field'), ctx = cv.getContext('2d');
const hitsEl = document.getElementById('hits');
const SCALE = 3, CELL = 16*SCALE;
const HEAD = 132;                      // header+marquee height reserved at top
function resize(){ cv.width = innerWidth; cv.height = innerHeight; layout(); }

// ---- prerender zodiac fighters ---------------------------------------------
const sheet = {};
for (const [sign, a] of Object.entries(ARCH)) {
  const c = document.createElement('canvas'); c.width = CELL; c.height = CELL;
  const x = c.getContext('2d');
  a.grid.forEach((row, yy) => [...row].forEach((ch, xx) => {
    const col = a.palette[ch];
    if (col) { x.fillStyle = `rgb(${col[0]},${col[1]},${col[2]})`;
      x.fillRect(xx*SCALE, yy*SCALE, SCALE, SCALE); }
  }));
  sheet[sign] = c;
}

// ---- prerender boss emblems (normal + white hit-mask) ----------------------
const BPX = 5;
function renderEmblem(grid, white){
  const c = document.createElement('canvas'); c.width = 16*BPX; c.height = 16*BPX;
  const x = c.getContext('2d');
  grid.forEach((row, yy) => [...row].forEach((ch, xx) => {
    const col = BOSS_PAL[ch]; if (!col) return;
    x.fillStyle = white ? '#ffffff' : `rgb(${col[0]},${col[1]},${col[2]})`;
    x.fillRect(xx*BPX, yy*BPX, BPX, BPX);
  }));
  return c;
}
const bossSheet = {};
for (const [label, grid] of Object.entries(BOSS_ART))
  bossSheet[label] = { img: renderEmblem(grid,false), white: renderEmblem(grid,true) };

// ---- helpers ---------------------------------------------------------------
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);
  t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

const meanDeep = PEOPLE.reduce((s,p)=>s+p.deep,0)/PEOPLE.length;
const meets = PEOPLE.map(p=>p.meet);
const meetMin = Math.min(...meets), meetMax = Math.max(...meets);

// kitsch pastel frame palettes
const PASTEL = ['#ffd1e8','#d6ffd1','#d1ecff','#fff6b0','#e9d1ff','#ffe0c2','#c2fff0','#ffd1c2','#e0ffb0','#f0c2ff'];
const MAT    = ['#ff3399','#33cc44','#3399ff','#ffcc00','#9933ff','#ff7722','#11ccaa','#ff4444','#88cc11','#cc33ff'];

// ---- bosses + frame layout -------------------------------------------------
const STDS = [...new Set(PEOPLE.map(p=>p.std))];
const bossIndex = Object.fromEntries(STDS.map((s,i)=>[s,i]));
const COLS = 7, ROWS = Math.ceil(STDS.length/COLS);
// seeded shuffle of grid slots so big crowds aren't clustered
const slots = [...Array(COLS*ROWS).keys()];
{ const sr = mulberry32(7); for (let i=slots.length-1;i>0;i--){ const j=Math.floor(sr()*(i+1)); [slots[i],slots[j]]=[slots[j],slots[i]]; } }

const BOSSES = STDS.map((label,i)=>{
  const r = mulberry32((i*2246822519 + 1013904223)>>>0);
  const count = PEOPLE.filter(p=>p.std===label).length;
  return { label, count, hue: Math.floor(i*360/STDS.length),
    pastel: PASTEL[i%PASTEL.length], mat: MAT[(i*3)%MAT.length],
    rot: (r()-0.5)*0.17, jx: r(), jy: r(), cellIdx: slots[i],
    flash:0, shake:0, cx:0, cy:0, w:0, h:0, cell:3, fighters:[] };
});

function layout(){
  const sx = cv.width/COLS, sy = (cv.height-HEAD)/ROWS;
  for (const b of BOSSES){
    const gx = b.cellIdx % COLS, gy = Math.floor(b.cellIdx / COLS);
    const pop = 0.82 + Math.min(b.count,12)/12 * 0.55;
    b.w = sx*1.72*pop; b.h = sy*1.74*pop;
    b.cx = sx*(gx+0.5) + (b.jx-0.5)*sx*0.5;
    b.cy = HEAD + sy*(gy+0.5) + (b.jy-0.5)*sy*0.45;
    b.cell = Math.max(2.3, Math.min(b.w, b.h)*0.36/16);
  }
}

// ---- fighters (one per person, living inside their boss's frame) -----------
let totalHits = 0;
for (const [i,p] of PEOPLE.entries()){
  const rng = mulberry32((i*2654435761)>>>0);
  const T = clamp(60 / (p.deep/meanDeep || 1), 18, 150);
  const mn = (p.meet - meetMin)/((meetMax-meetMin)||1);
  const speed = lerp(210, 40, clamp(mn,0,1));
  const f = {
    sign: p.sign, rng, T, speed, coffee: p.coffee,
    alpha: 0.22 + (p.level-1)/4 * 0.78,
    edge: Math.floor(rng()*4), frac: rng(), phase: rng()*6.28,
    state:'idle', t:0, nextAt: rng()*T,
    lx:0, ly:0, vx:0, vy:0, sx0:0, sy0:0,
  };
  BOSSES[bossIndex[p.std]].fighters.push(f);
}

// fighter home: a point just beyond a chosen frame edge (frame-local coords)
function homeLocal(f, hw, hh){
  const m = 30;
  switch(f.edge){
    case 0: return { x: lerp(-hw,hw,f.frac), y: -hh - m };   // top
    case 1: return { x: hw + m, y: lerp(-hh,hh,f.frac) };    // right
    case 2: return { x: lerp(-hw,hw,f.frac), y: hh + m };    // bottom
    default:return { x: -hw - m, y: lerp(-hh,hh,f.frac) };   // left
  }
}

// ---- main loop -------------------------------------------------------------
let last = performance.now();
function frame(now){
  const dt = Math.min(0.05, (now-last)/1000); last = now;
  const clock = now/1000;
  ctx.clearRect(0,0,cv.width,cv.height);
  // loud "wallpaper" behind the frames
  ctx.fillStyle = '#2a004d'; ctx.fillRect(0,0,cv.width,cv.height);
  ctx.globalAlpha = 0.12;
  for (let y=0;y<cv.height;y+=24){ for (let x=0;x<cv.width;x+=24){
    ctx.fillStyle = ((x+y)/24)%2 ? '#ff00aa' : '#00e5ff';
    ctx.fillRect(x,y,12,12);
  }}
  ctx.globalAlpha = 1;

  for (const b of BOSSES){
    b.flash = Math.max(0, b.flash - dt*4);
    b.shake = Math.max(0, b.shake - dt*6);
    drawFrame(b, clock, dt);
  }
  hitsEl.textContent = totalHits.toLocaleString();
  requestAnimationFrame(frame);
}

function drawFrame(b, clock, dt){
  const hw = b.w/2, hh = b.h/2;
  ctx.save();
  ctx.translate(b.cx, b.cy); ctx.rotate(b.rot);
  // drop shadow plate ("hung on the wall")
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 16;
  ctx.shadowOffsetX = 5; ctx.shadowOffsetY = 8;
  ctx.fillStyle = b.mat; ctx.fillRect(-hw-7,-hh-7, b.w+14, b.h+14);   // frame mat
  ctx.shadowColor = 'transparent';
  ctx.fillStyle = b.pastel; ctx.fillRect(-hw,-hh, b.w, b.h);          // pastel pane

  // ---- clipped arena: boss + its fighters ----
  ctx.save();
  ctx.beginPath(); ctx.rect(-hw,-hh, b.w, b.h); ctx.clip();
  drawBossLocal(b, clock);
  const reach = b.cell*16*0.42 + 8;
  for (const f of b.fighters) stepFighter(f, b, dt, clock, hw, hh, reach);
  ctx.restore();

  // ---- frame chrome on top (not clipped) ----
  ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.strokeRect(-hw,-hh,b.w,b.h);
  ctx.fillStyle = b.mat; ctx.fillRect(-hw,-hh, b.w, 17);              // title bar
  ctx.fillStyle = '#10101a';
  ctx.font = 'bold 11px "Comic Sans MS",cursive'; ctx.textAlign='center';
  ctx.fillText(b.label + '  ×' + b.count, 0, -hh+13);
  // little "nail" at top
  ctx.fillStyle='#bbb'; ctx.beginPath(); ctx.arc(0,-hh-7,3,0,6.28); ctx.fill();
  ctx.restore();
}

function drawBossLocal(b, clock){
  const W = 16*b.cell;
  const bob = Math.sin(clock*2 + b.cx*0.01)*2.5;
  const sh = b.shake*6;
  const cx = (Math.random()-0.5)*sh, cy = bob + (Math.random()-0.5)*sh;
  // halo
  const g = ctx.createRadialGradient(cx,cy,0,cx,cy,W*0.85);
  const pulse = 0.22 + 0.12*Math.sin(clock*4 + b.hue) + b.flash*0.4;
  g.addColorStop(0, `hsla(${b.hue},80%,55%,${pulse.toFixed(3)})`);
  g.addColorStop(1, 'hsla(0,0%,0%,0)');
  ctx.fillStyle=g; ctx.beginPath(); ctx.arc(cx,cy,W*0.85,0,6.28); ctx.fill();
  const art = bossSheet[b.label];
  const dx = cx-W/2, dy = cy-W/2;
  ctx.imageSmoothingEnabled = false;
  if (art){
    ctx.drawImage(art.img, dx,dy,W,W);
    if (b.flash>0){ ctx.globalAlpha=Math.min(1,b.flash); ctx.drawImage(art.white,dx,dy,W,W); ctx.globalAlpha=1; }
  } else { ctx.fillStyle=`hsl(${b.hue},60%,52%)`; ctx.beginPath(); ctx.arc(cx,cy,W*0.4,0,6.28); ctx.fill(); }
}

function stepFighter(f, b, dt, clock, hw, hh, reach){
  const home = homeLocal(f, hw, hh);
  switch(f.state){
    case 'idle':
      f.lx = home.x; f.ly = home.y;
      if (clock >= f.nextAt) f.state = 'charge';
      break;
    case 'charge': {
      const d = Math.hypot(f.lx, f.ly) || 1;
      f.lx -= f.lx/d * f.speed * dt; f.ly -= f.ly/d * f.speed * dt;
      if (d < reach){ f.state='strike'; f.t=0.18; totalHits++; b.flash=1; b.shake=1; }
      break; }
    case 'strike':
      f.t -= dt;
      if (f.t<=0){ f.state='recoil'; f.t=0.4;
        const d=Math.hypot(f.lx,f.ly)||1; f.vx=f.lx/d*300; f.vy=f.ly/d*300; }
      break;
    case 'recoil':
      f.lx += f.vx*dt; f.ly += f.vy*dt; f.vx*=0.88; f.vy*=0.88; f.t-=dt;
      if (f.t<=0){ f.state='return'; f.t=0.5; f.sx0=f.lx; f.sy0=f.ly; }
      break;
    case 'return': {
      f.t-=dt; const k=clamp(1-f.t/0.5,0,1);
      f.lx = lerp(f.sx0, home.x, k); f.ly = lerp(f.sy0, home.y, k);
      if (f.t<=0){ f.state='idle'; f.nextAt = clock + f.T; }
      break; }
  }
  drawFighter(f, clock);
}

function drawFighter(f, clock){
  const j = f.coffee * 0.9;
  const jx = (f.rng()-0.5)*j*2 + Math.sin(clock*22+f.phase)*j*0.4;
  const jy = (f.rng()-0.5)*j*2 + Math.cos(clock*19+f.phase)*j*0.4;
  const striking = f.state==='strike';
  const s = striking ? 1.25 : 1;
  const w = CELL*s;
  ctx.globalAlpha = f.alpha;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(sheet[f.sign], f.lx+jx-w/2, f.ly+jy-w/2, w, w);
  ctx.globalAlpha = 1;
  if (striking){
    ctx.strokeStyle='#fff200'; ctx.lineWidth=2;
    for(let k=0;k<6;k++){ const a=k/6*6.28; ctx.beginPath();
      ctx.moveTo(f.lx+jx,f.ly+jy); ctx.lineTo(f.lx+jx+Math.cos(a)*13,f.ly+jy+Math.sin(a)*13); ctx.stroke(); }
  }
}

resize(); addEventListener('resize', resize);
requestAnimationFrame(frame);
</script></body></html>"""

out = (HTML
       .replace("__ARCH__", json.dumps(ARCH))
       .replace("__PEOPLE__", json.dumps(PEOPLE))
       .replace("__BOSSART__", json.dumps(BOSS_ART))
       .replace("__BOSSPAL__", json.dumps(BOSS_PAL))
       .replace("__B__", str(len(dist))))
with open("index.html", "w") as f:
    f.write(out)
print("wrote index.html")
