"""Sports Edge — Instagram image renderer.

Usage: python3 render.py posts.json outdir
posts.json: [{"type": "...", "file": "name.png", ...fields}]
Types: cover, call, locked, record, calledit, exact, streak, story, week
"""
import json, sys, asyncio, pathlib, html
from playwright.async_api import async_playwright

F = "/home/claude/google/fonts/ofl"
CSS = f"""
@font-face{{font-family:Saira;src:url('file://{F}/saira/Saira[wdth,wght].ttf');font-weight:100 900}}
@font-face{{font-family:Barlow;src:url('file://{F}/barlow/Barlow-Regular.ttf');font-weight:400}}
@font-face{{font-family:Barlow;src:url('file://{F}/barlow/Barlow-Medium.ttf');font-weight:500}}
@font-face{{font-family:Azeret;src:url('file://{F}/azeretmono/AzeretMono[wght].ttf');font-weight:100 900}}
*{{box-sizing:border-box}} body{{margin:0}}
.f{{width:1080px;height:1350px;padding:72px;background:#06070E;color:#E9EBF7;font-family:Barlow,sans-serif;display:flex;flex-direction:column}}
.m{{font-family:Azeret,monospace;letter-spacing:.2em;text-transform:uppercase}}
.s{{font-family:Saira,sans-serif;font-weight:800;text-transform:uppercase}}
.dim{{color:#8B92B7}} .home{{color:#FFB23F}} .away{{color:#7F6DFF}} .good{{color:#35D3A0}}
.card{{background:#0B0E1A;border:2px solid #1C2340}}
"""
LOCK = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2.5"><rect x="5" y="11" width="14" height="10" rx="1"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'
e = lambda x: html.escape(str(x))


def cover(p):
    return f"""<div class="f" style="padding:80px;justify-content:space-between">
<span class="m dim" style="font-size:26px;display:flex;align-items:center;gap:14px"><span style="width:14px;height:14px;border-radius:50%;background:#35D3A0"></span>{e(p['label'])}</span>
<h1 class="s" style="margin:0;font-size:168px;line-height:.92;letter-spacing:-.02em">The call<br><span class="home">is in.</span></h1>
<span class="m dim" style="font-size:26px">Sports Edge</span></div>"""


def team_row(side, name, score):
    col = '#FFB23F' if side == 'HOME' else '#7F6DFF'
    return f"""<div class="card" style="display:flex;align-items:center;justify-content:space-between;padding:36px 44px;box-shadow:inset 10px 0 0 {col}">
<div style="display:flex;flex-direction:column;gap:6px"><span class="m" style="font-size:22px;color:{col}">{side}</span>
<span class="s" style="font-size:{84 if len(name) < 14 else 64}px;line-height:1">{e(name)}</span></div>
<span class="s" style="font-size:96px;font-weight:700;color:{col}">{e(score)}</span></div>"""


def call(p):
    pct = int(round(p['prob'] * 100))
    pc = '#FFB23F' if p['pick_side'] == 'home' else '#7F6DFF'
    left, right = ('#FFB23F', '#3B3183')
    homep = pct if p['pick_side'] == 'home' else 100 - pct
    return f"""<div class="f" style="gap:44px">
<div class="m dim" style="display:flex;justify-content:space-between;font-size:24px"><span>{e(p['label'])}</span><span>{e(p['kickoff'])}</span></div>
<div style="display:flex;flex-direction:column;gap:20px">{team_row('HOME', p['home'], p['hs'])}{team_row('AWAY', p['away'], p['as'])}
<span class="m dim" style="font-size:22px">Projected score</span></div>
<div style="display:flex;flex-direction:column;gap:22px;border-top:2px solid #1C2340;padding-top:40px">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="s" style="font-size:72px">Pick: <span style="color:{pc}">{e(p['pick'])}</span></span><span class="s" style="font-size:72px;font-weight:700">{pct}%</span></div>
<div style="height:28px;background:{right};display:flex"><div style="width:{homep}%;background:{left}"></div></div>
<div class="m dim" style="display:flex;justify-content:space-between;font-size:22px;letter-spacing:.12em"><span>{e(p['home_code'])} win {homep}%</span><span>{e(p['away_code'])} win {100-homep}%</span></div></div>
<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;background:#111629;border:2px solid #2A3358;padding:24px 32px" class="m">
<span class="good" style="display:flex;align-items:center;gap:14px;font-size:22px;letter-spacing:.12em">{LOCK.format(s=26,c='#35D3A0')}Locked {e(p['locked'])}</span>
<span class="dim" style="font-size:22px;letter-spacing:.12em">{e(p['before'])} before kick-off</span></div></div>"""


def locked(p):
    pad = '22px 32px' if len(p['games']) > 3 else '30px 36px'
    rows = ''.join(f"""<div class="card" style="padding:{pad};display:flex;flex-direction:column;gap:16px">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="s" style="font-weight:700;font-size:48px"><span class="home">{e(g['home'])}</span> <span class="dim" style="font-size:32px">v</span> <span class="away">{e(g['away'])}</span></span><span class="m dim" style="font-size:22px;letter-spacing:.12em">{e(g['time'])}</span></div>
<div class="m dim" style="height:56px;border:2px dashed #2A3358;background:repeating-linear-gradient(135deg,#111629 0 12px,#0B0E1A 12px 24px);display:flex;align-items:center;justify-content:center;gap:14px;font-size:22px">{LOCK.format(s=22,c='#8B92B7')}Pick hidden</div></div>""" for g in p['games'])
    n = len(p['games'])
    return f"""<div class="f" style="gap:{30 if n > 3 else 40}px">
<div class="m dim" style="display:flex;justify-content:space-between;font-size:24px"><span>{e(p['label_left'])}</span><span>{e(p['label'])}</span></div>
<h1 class="s" style="margin:0;font-size:92px;line-height:.95">{e(p.get('title', f"{n} more call{'s' if n != 1 else ''}."))}<br><span class="away">Already locked.</span></h1>
<div style="display:flex;flex-direction:column;gap:{16 if n > 3 else 22}px">{rows}</div>
<div style="margin-top:auto;display:flex;flex-direction:column;gap:14px"><span class="s" style="font-weight:700;font-size:46px">Unlock them in the app</span>
<span class="dim" style="font-size:34px">Your first unlock is free. Full working on every call.</span></div></div>"""


def marks(s, size=40):
    return ''.join(f'<span class="m" style="width:{size}px;height:{size}px;display:flex;align-items:center;justify-content:center;font-size:{size*0.6:.0f}px;letter-spacing:0;color:#06070E;background:{"#35D3A0" if c == "w" else "#FF5C6E"}">{"✓" if c == "w" else "✗"}</span>' for c in s)


def record(p):
    rows = ''.join(f"""<div class="card" style="padding:28px 36px;display:flex;flex-direction:column;gap:18px">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="s" style="font-weight:700;font-size:44px">{e(c['name'])}</span><span class="s" style="font-weight:700;font-size:44px">{sum(x=='w' for x in c['marks'])} from {len(c['marks'])}</span></div>
<div style="display:flex;flex-wrap:wrap;gap:8px">{marks(c['marks'][-17:])}</div></div>""" for c in p['comps'])
    return f"""<div class="f" style="gap:34px">
<div class="m dim" style="font-size:24px">The record · last 8 days</div>
<h1 class="s" style="margin:0;font-size:92px;line-height:.95">Wins and misses.<br><span class="good">All on record.</span></h1>
<div style="display:flex;flex-direction:column;gap:20px">{rows}</div>
<div style="margin-top:auto;background:#FFB23F;color:#06070E;padding:36px 40px;display:flex;flex-direction:column;gap:8px">
<span class="s" style="font-size:54px">Next calls are already in</span><span class="m" style="font-size:24px;letter-spacing:.12em">Link in bio · first unlock free</span></div></div>"""


def calledit(p):
    return f"""<div class="f" style="gap:40px">
<div class="m dim" style="display:flex;justify-content:space-between;font-size:24px"><span>{e(p['label'])}</span><span>{e(p['date'])}</span></div>
<div style="display:flex;align-items:center;gap:28px"><svg width="100" height="100" viewBox="0 0 24 24" fill="none" stroke="#35D3A0" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"><circle cx="12" cy="12" r="10"/><path d="M7 12.5l3.2 3.2L17 9"/></svg>
<h1 class="s good" style="margin:0;font-size:120px;line-height:.9">Called it.</h1></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
<div class="card" style="padding:32px 36px;display:flex;flex-direction:column;gap:14px"><span class="m dim" style="font-size:22px">Our call</span><span class="s home" style="font-size:60px">{e(p['pick'])}</span><span class="m" style="font-size:24px;letter-spacing:.05em">{e(p['proj'])}</span></div>
<div class="card" style="border-color:#35D3A0;padding:32px 36px;display:flex;flex-direction:column;gap:14px"><span class="m dim" style="font-size:22px">Final score</span><span class="s" style="font-size:60px">{e(p['final'])}</span><span class="m" style="font-size:24px;letter-spacing:.05em">{e(p['vs'])}</span></div></div>
<div class="m good" style="display:flex;align-items:center;gap:14px;background:#111629;border:2px solid #2A3358;padding:24px 32px;font-size:22px;letter-spacing:.12em">{LOCK.format(s=26,c='#35D3A0')}Call locked {e(p['locked'])}</div>
{f'<div style="margin-top:auto;border-top:2px solid #1C2340;padding-top:32px;display:flex;justify-content:space-between;align-items:baseline"><span class="m dim" style="font-size:24px">{e(p["record_label"])}</span><span class="s" style="font-weight:700;font-size:52px">{e(p["record"])}</span></div>' if p.get('record') else ''}
<div style="margin-top:auto;display:flex;justify-content:flex-end"><span class="s home" style="font-weight:700;font-size:30px;letter-spacing:.12em">Link in bio</span></div></div>"""


def exact(p):
    return f"""<div class="f" style="padding:80px;justify-content:space-between">
<span class="m dim" style="font-size:26px">{e(p['label'])}</span>
<div style="display:flex;flex-direction:column;gap:28px"><span class="m good" style="font-size:28px;letter-spacing:.3em">Exact score</span>
<h1 class="s" style="margin:0;font-size:300px;line-height:.85;letter-spacing:-.03em"><span class="home">{e(p['hs'])}</span><span style="color:#5A6186">–</span><span class="away">{e(p['as'])}</span></h1>
<div class="m" style="display:grid;grid-template-columns:1fr 1fr;gap:20px;font-size:26px;letter-spacing:.12em">
<div style="border-top:2px solid #2A3358;padding-top:18px;display:flex;flex-direction:column;gap:8px"><span class="dim">Our call</span><span>{e(p['line'])}</span></div>
<div style="border-top:2px solid #35D3A0;padding-top:18px;display:flex;flex-direction:column;gap:8px"><span class="dim">Full time</span><span>{e(p['line'])}</span></div></div></div>
<span class="s" style="font-weight:700;font-size:40px">{e(p['teams'])} <span class="dim">Called to the point.</span></span></div>"""


def streak(p):
    cells = ''.join(f'<div style="display:flex;flex-direction:column;gap:12px;align-items:center"><div style="width:100%;height:96px;background:#35D3A0;display:flex;align-items:center;justify-content:center"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#06070E" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div><span class="m dim" style="font-size:20px;letter-spacing:.08em">{e(g)}</span></div>' for g in p['games'][-10:])
    return f"""<div class="f" style="padding:80px;justify-content:space-between">
<span class="m dim" style="font-size:26px">{e(p['label'])}</span>
<div style="display:flex;flex-direction:column;gap:40px"><h1 class="s" style="margin:0;font-size:200px;line-height:.88;letter-spacing:-.02em"><span class="good">{len(p['games'])}</span> in<br>a row.</h1>
<div style="display:grid;grid-template-columns:repeat({min(len(p['games']),10)},1fr);gap:12px">{cells}</div></div>
<span class="s" style="font-weight:700;font-size:40px">{e(p['cta'])} <span class="home">Link in bio.</span></span></div>"""


def story(p):
    return f"""<div class="f" style="height:1920px;padding:260px 80px 360px;justify-content:space-between">
<span class="m dim" style="font-size:30px">{e(p['label'])}</span>
<div style="display:flex;flex-direction:column;gap:30px"><span class="s" style="font-weight:700;font-size:64px">The call drops in</span>
<h1 class="s home" style="margin:0;font-size:360px;line-height:.85">{e(p['in'])}</h1>
<div class="s" style="display:flex;align-items:baseline;gap:24px;font-size:96px"><span class="home">{e(p['home'])}</span><span class="dim" style="font-size:52px">v</span><span class="away">{e(p['away'])}</span></div></div>
<div style="height:220px"></div></div>"""


def week(p):
    rows = ''.join(f"""<div style="display:grid;grid-template-columns:repeat(4,1fr);align-items:baseline;padding:22px 0;border-bottom:2px solid #1C2340" class="s">
<span style="font-weight:700;font-size:42px">{e(r['name'])}</span><span style="text-align:right;font-weight:700;font-size:42px">{r['right']+r['missed']}</span>
<span class="good" style="text-align:right;font-weight:700;font-size:42px">{r['right']}</span><span style="text-align:right;font-weight:700;font-size:42px;color:#FF5C6E">{r['missed']}</span></div>""" for r in p['rows'])
    miss = f"""<div class="card" style="padding:28px 36px;display:flex;flex-direction:column;gap:10px"><span class="m dim" style="font-size:22px">Biggest miss</span><span style="font-size:32px;line-height:1.35">{e(p['miss'])}</span></div>""" if p.get('miss') else ''
    return f"""<div class="f" style="gap:36px">
<div class="m dim" style="display:flex;justify-content:space-between;font-size:24px"><span>Week in review</span><span>{e(p['dates'])}</span></div>
<h1 class="s" style="margin:0;font-size:80px;line-height:.95">Every call.<br><span class="dim">Not just the good ones.</span></h1>
<div><div class="m dim" style="display:grid;grid-template-columns:repeat(4,1fr);padding-bottom:16px;border-bottom:2px solid #2A3358;font-size:22px"><span>Comp</span><span style="text-align:right">Calls</span><span style="text-align:right">Right</span><span style="text-align:right">Missed</span></div>{rows}</div>
{miss}<div style="margin-top:auto;display:flex;justify-content:flex-end"><span class="s home" style="font-weight:700;font-size:30px;letter-spacing:.12em">Full log in app</span></div></div>"""


T = dict(cover=cover, call=call, locked=locked, record=record, calledit=calledit, exact=exact, streak=streak, story=story, week=week)


# ---------- v2 "loud" style ----------
GLOW = "background:#05060C;background-image:radial-gradient(900px 700px at {a} ,{c1},transparent 60%),radial-gradient(800px 700px at {b},{c2},transparent 60%),repeating-linear-gradient(115deg,rgba(255,255,255,.025) 0 2px,transparent 2px 14px);"

def bg(a="0% 0%", c1="rgba(255,178,63,.35)", b="100% 100%", c2="rgba(127,109,255,.40)"):
    return GLOW.format(a=a, b=b, c1=c1, c2=c2)

def chip(t, col="#E9EBF7", fill="rgba(255,255,255,.06)"):
    return f'<span class="m" style="display:inline-flex;align-items:center;gap:12px;padding:12px 22px;border:2px solid {col};color:{col};background:{fill};font-size:24px;letter-spacing:.2em;border-radius:999px">{e(t)}</span>'

def cover2(p):
    return f"""<div class="f" style="padding:80px;justify-content:space-between;{bg('10% 20%','rgba(255,178,63,.45)','95% 90%','rgba(127,109,255,.55)')}position:relative;overflow:hidden">
<div style="display:flex;justify-content:space-between">{chip(p['label'])}<span class="m" style="font-size:24px;letter-spacing:.2em;color:#E9EBF7">{e(p.get('date',''))}</span></div>
<div style="position:relative">
<div class="s" style="position:absolute;right:-60px;top:-170px;font-size:520px;line-height:.8;color:transparent;-webkit-text-stroke:3px rgba(255,255,255,.08)">{e(p.get('n','4'))}</div>
<h1 class="s" style="margin:0;font-size:190px;line-height:.86;letter-spacing:-.03em;position:relative">THE<br>CALL<br><span style="background:linear-gradient(90deg,#FFB23F,#FF7A3F);-webkit-background-clip:text;color:transparent">IS IN.</span></h1></div>
<div style="display:flex;align-items:center;gap:18px"><span style="width:56px;height:6px;background:#FFB23F"></span><span class="m" style="font-size:26px;letter-spacing:.25em">SPORTS EDGE</span></div></div>"""

def call2(p):
    pct = int(round(p['prob']*100)); pc = '#FFB23F' if p['pick_side']=='home' else '#7F6DFF'
    pick_team = p['home'] if p['pick_side']=='home' else p['away']; other = p['away'] if p['pick_side']=='home' else p['home']
    where = 'at' if p['pick_side']=='away' else 'v'
    return f"""<div class="f" style="padding:80px;justify-content:space-between;{bg('100% 0%','rgba(127,109,255,.55)','0% 100%','rgba(255,178,63,.30)')}position:relative;overflow:hidden">
<div class="s" style="position:absolute;right:-40px;bottom:120px;font-size:430px;line-height:.8;color:transparent;-webkit-text-stroke:3px rgba(255,255,255,.07)">{pct}%</div>
<div style="display:flex;justify-content:space-between;align-items:center">{chip(p['label'], pc, 'rgba(0,0,0,.25)')}<span class="m" style="font-size:24px;letter-spacing:.15em">{e(p['kickoff'])}</span></div>
<div style="position:relative;display:flex;flex-direction:column;gap:18px">
<span class="m dim" style="font-size:28px;letter-spacing:.3em">OUR CALL</span>
<h1 class="s" style="margin:0;font-size:{150 if len(pick_team)<11 else 118}px;line-height:.88;letter-spacing:-.02em;color:{pc}">{e(pick_team)}</h1>
<div style="display:flex;align-items:center;gap:24px"><span class="s" style="font-size:96px;line-height:1;background:#E9EBF7;color:#05060C;padding:6px 26px;transform:rotate(-3deg);display:inline-block">{e(p['margin'])}</span>
<span class="s" style="font-size:44px;color:#8B92B7">{where} {e(other)}</span></div>
<span class="m" style="font-size:30px;letter-spacing:.1em;margin-top:18px">PROJECTED {e(p['score'])}</span></div>
<div style="position:relative;display:flex;flex-direction:column;gap:16px">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="s" style="font-size:120px;line-height:1">{pct}%</span><span class="m dim" style="font-size:24px;letter-spacing:.2em">CONFIDENCE</span></div>
<div style="height:20px;background:rgba(255,255,255,.08);border-radius:10px;overflow:hidden"><div style="width:{pct}%;height:100%;background:linear-gradient(90deg,{pc},#E9EBF7)"></div></div>
<div class="m good" style="display:flex;align-items:center;gap:12px;font-size:22px;letter-spacing:.14em;margin-top:8px">{LOCK.format(s=24,c='#35D3A0')}LOCKED {e(p['locked'])} · BEFORE KICK-OFF</div></div></div>"""

def calledit2(p):
    return f"""<div class="f" style="padding:80px;justify-content:space-between;{bg('50% 30%','rgba(53,211,160,.40)','100% 100%','rgba(127,109,255,.30)')}position:relative;overflow:hidden">
<div style="display:flex;justify-content:space-between;align-items:center">{chip(p['label'],'#35D3A0','rgba(0,0,0,.25)')}<span class="m" style="font-size:24px;letter-spacing:.15em">{e(p['date'])}</span></div>
<div style="position:relative">
<div class="m" style="position:absolute;right:0;top:-40px;transform:rotate(8deg);border:4px solid #35D3A0;color:#35D3A0;padding:14px 22px;font-size:26px;letter-spacing:.2em;font-weight:500">✓ LOCKED BEFORE KICK-OFF</div>
<h1 class="s" style="margin:0;font-size:200px;line-height:.85;letter-spacing:-.03em">CALLED<br><span style="color:#35D3A0">IT.</span></h1></div>
<div style="display:flex;flex-direction:column;gap:14px">
<span class="s" style="font-size:250px;line-height:.82;letter-spacing:-.04em">{e(p['final_score'])}</span>
<span class="s" style="font-size:56px">{e(p['headline'])}</span>
<span class="m dim" style="font-size:28px;letter-spacing:.12em">{e(p['proj'])}</span></div></div>"""

T.update(cover2=cover2, call2=call2, calledit2=calledit2)


async def main(src, out):
    posts = json.load(open(src))
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        for p in posts:
            h = 1920 if p['type'] == 'story' else 1350
            pg = await b.new_page(viewport={"width": 1080, "height": h})
            doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{T[p['type']](p)}</body></html>"
            f = out / (p['file'][:-4] + '.html'); f.write_text(doc)
            await pg.goto(f"file://{f}"); await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=str(out / p['file'])); f.unlink(); await pg.close()
            print("rendered", p['file'])
        await b.close()

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
