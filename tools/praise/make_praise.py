# 산타마을 '오늘의 칭찬쪽지' 모음 글 그림 4장 만들기 (2026-12-21 대표 확정 시안)
# 사용: python3 make_praise.py notes.json OUT_DIR
#  notes.json = {"date":"12월 22일","count":63,"likes":149,"notes":[{"t":글,"p":종이0-3,"d":그림0-3,"lk":공감수},...]}  (그날 0시 이후, 테스트·지움·숨김 제외)
#  누적으로 낼 때(12/22 대표 결정): count·likes 는 지금까지 합계, "cover":[쪽지 전부, 새것부터] 를 더하면 표지가 '산타마을 트리에 …'로 바뀌고 전체 쪽지를 깐다. notes 는 그대로 그날 쪽지(공감왕·쪽지 4장용)
#  OUT_DIR 에 1.jpg~4.jpg (1080×1350)
#  1 표지: 쪽지 전부(최대 80장) 겹쳐 깔기 + 숫자 / 2 공감왕 쪽지 1장 / 3 공감 많은 쪽지 4장 / 4 아직 안 쓴 분께(고정)
#  필요: playwright + chrome(/usr/bin/google-chrome)
import json, sys, os, random, base64, html, re
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, 'assets')
def b64(p, mt): return f"data:{mt};base64," + base64.b64encode(open(os.path.join(A, p), 'rb').read()).decode()
PC = ['#FFFFFF', '#F7D9D2', '#DDE8D6', '#F6E3A1']
SK = ['<svg viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.2 6.6.8-4.9 4.6 1.3 6.6L12 17.4 6.1 20.7l1.3-6.6-4.9-4.6 6.6-.8z" fill="#E9B93B"/></svg>',
      '<svg viewBox="0 0 24 24"><path d="M12 21C4.5 15.5 2 11.5 3.5 7.5 5 4 9.5 4 12 7.5 14.5 4 19 4 20.5 7.5 22 11.5 19.5 15.5 12 21z" fill="#C8362B"/></svg>',
      '<svg viewBox="0 0 24 24" fill="none" stroke-linecap="round"><circle cx="11" cy="12" r="8" fill="#3E6B48"/><path d="M5 9c4 1 8 4 10 9M4 13c3 0 7 2 9 6M8 5c4 2 8 6 9 11" stroke="#DDE8D6" stroke-width="1.5"/><path d="M17 17c2 1 3 3 5 3" stroke="#3E6B48" stroke-width="2"/></svg>',
      '<svg viewBox="0 0 24 24" fill="none" stroke="#5A8FC8" stroke-width="2" stroke-linecap="round"><path d="M12 2v20M3.3 7l17.4 10M20.7 7L3.3 17M12 6l-2.5-2.5M12 6l2.5-2.5M12 18l-2.5 2.5M12 18l2.5 2.5"/></svg>']
# 마을의 예시 문구(누르면 채워지는 것) — 공감왕·쪽지 고르기에서는 뺀다(회원이 직접 쓴 글을 보여 주려고)
HINT = {'끝까지 완성한 나, 정말 잘했어', '풀고 다시 뜬 끈기 칭찬해', '올해 뜨개를 시작한 나 대견해', '한 해 동안 수고 많았어'}
def good(t):   # 뜻이 있는 쪽지만(한글 단어 2개 이상 또는 6자 이상) · 개인정보 같은 것 제외
    if re.search(r'(\d[\s.\-]?){8,}|https?:|www\.|@|카톡|오픈\s*채팅|계좌', t): return False
    return len(re.findall(r'[가-힣]{2,}', t)) >= 2
def esc(t): return html.escape(t)
def wrap(t, n):   # 손글씨 쪽지용 줄바꿈(어절 단위)
    out, line = [], ''
    for w in t.split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    if line: out.append(line)
    return '<br>'.join(esc(x) for x in out)
def note(t, p, d, lk, w, fs, rot, n):
    return f'<div class="note" style="width:{w}px;background:{PC[p]};transform:rotate({rot}deg)"><i class="pin"></i><i class="sk">{SK[d]}</i><p style="font-size:{fs}px">{wrap(t, n)}</p><small>♥ 공감 {lk}</small></div>'
CSS = lambda: f"""@font-face{{font-family:pen;src:url({b64('pen.ttf','font/ttf')})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;overflow:hidden;font-family:'Noto Sans CJK KR',sans-serif;color:#fff}}
.s{{position:relative;width:1080px;height:1350px;background-size:cover;display:flex;flex-direction:column;align-items:center;padding:96px 80px 0}}
.tag{{background:#D9403A;color:#fff;font-weight:800;font-size:34px;border-radius:999px;padding:10px 30px;letter-spacing:-.01em}}
h1{{font-size:80px;line-height:1.22;text-align:center;margin-top:34px;letter-spacing:-.03em;font-weight:900;text-shadow:0 4px 18px rgba(0,0,0,.35)}}
h1 em{{font-style:normal;color:#C9F08A}}
.sub{{font-size:38px;margin-top:22px;opacity:.95;text-align:center;font-weight:600}}
.note{{position:relative;border-radius:14px 14px 40px 14px;padding:64px 38px 46px;color:#3A2E25;box-shadow:0 10px 0 rgba(0,0,0,.12),0 18px 40px rgba(0,0,0,.28)}}
.note .pin{{position:absolute;left:50%;top:20px;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:rgba(0,0,0,.22)}}
.note .sk{{position:absolute;right:20px;top:16px;width:52px;height:52px}}
.note p{{font-family:pen;line-height:1.15;word-break:keep-all;overflow-wrap:anywhere}}
.note small{{position:absolute;right:28px;bottom:14px;font-size:25px;color:rgba(0,0,0,.45);font-weight:700}}
.foot{{position:absolute;left:0;right:0;bottom:56px;text-align:center;font-weight:700;font-size:30px;opacity:.9}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:44px 40px;margin-top:64px}}
.mn{{position:absolute;border-radius:9px 9px 24px 9px;padding:34px 18px 22px;color:#3A2E25;min-height:150px;box-shadow:0 6px 0 rgba(0,0,0,.1),0 12px 26px rgba(0,0,0,.3)}}
.mn .pin{{position:absolute;left:50%;top:11px;width:13px;height:13px;margin-left:-6px;border-radius:50%;background:rgba(0,0,0,.22)}}
.mn .sk{{position:absolute;right:11px;top:9px;width:30px;height:30px}}
.mn p{{font-family:pen;line-height:1.12;word-break:keep-all;overflow-wrap:anywhere}}
.ttl{{position:absolute;left:90px;right:90px;top:380px;z-index:100;background:rgba(28,40,26,.9);border-radius:40px;padding:46px 40px 50px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.45);border:3px solid rgba(255,255,255,.15)}}
.ttl .tag{{display:inline-block}}.ttl h1{{margin-top:24px;font-size:84px}}.ttl .sub{{margin-top:18px}}
.big{{font-size:72px;font-weight:900;text-align:center;line-height:1.24;margin-top:34px;letter-spacing:-.03em;text-shadow:0 4px 18px rgba(0,0,0,.35)}}
.big em{{font-style:normal;color:#C9F08A}}
.lead2{{font-size:36px;text-align:center;margin-top:22px;font-weight:600;line-height:1.5;opacity:.95}}
.blank p{{color:rgba(58,46,37,.38)}}
.cursor{{display:inline-block;width:5px;height:78px;background:#3A2E25;vertical-align:-10px;margin-left:6px;opacity:.7}}
.steps{{margin-top:56px;background:rgba(255,255,255,.96);color:#22362A;border-radius:28px;padding:34px 40px;width:100%;font-size:36px;font-weight:700;display:flex;flex-direction:column;gap:22px}}
.steps>div{{display:flex;align-items:center;gap:16px}}
.steps i{{font-style:normal;flex:none;width:48px;height:48px;border-radius:50%;background:#D9403A;color:#fff;display:flex;align-items:center;justify-content:center;font-size:26px}}
.steps .k{{display:inline-flex;align-items:center;height:60px;padding:0 26px;border-radius:999px;background:#22362A;color:#fff;font-size:34px;line-height:1}}"""
def main(src, out):
    D = json.load(open(src)); N = D['notes']; os.makedirs(out, exist_ok=True)
    bg1, bg2 = b64('bg1.jpg', 'image/jpeg'), b64('bg2.jpg', 'image/jpeg')
    pick = sorted([n for n in N if good(n['t']) and n['t'].strip() not in HINT], key=lambda n: -n.get('lk', 0))
    if not pick: pick = sorted([n for n in N if good(n['t'])], key=lambda n: -n.get('lk', 0))
    top, four = pick[0], pick[1:5]
    # 1 표지
    random.seed(D['date']); allN = (D.get('cover') or N)[:80]; cols = 7; rows = max(1, -(-len(allN) // cols)); cw, ch = 1080 / cols, 1350 / rows
    order = list(range(len(allN))); random.shuffle(order); items = []
    for k, i in enumerate(order):
        n = allN[i]; c, r = k % cols, k // cols; w = random.randint(230, 280)
        x = c * cw + cw / 2 - w / 2 + random.uniform(-26, 26); y = r * ch + random.uniform(-30, 10); L = len(n['t'])
        fs = 30 if L <= 14 else 25 if L <= 30 else 21
        items.append(f'<div class="mn" style="left:{x:.0f}px;top:{y:.0f}px;width:{w}px;background:{PC[n["p"]]};transform:rotate({random.uniform(-13,13):.1f}deg);z-index:{random.randint(1,60)}"><i class="pin"></i><i class="sk">{SK[n["d"]]}</i><p style="font-size:{fs}px">{esc(n["t"])}</p></div>')
    S = [f"""<div class="s" style="background-image:url({bg1});padding:0;display:block">{''.join(items)}
<div class="ttl"><div class="tag">{esc(D['date'])} · 산타마을</div><h1>{'산타마을 트리에' if D.get('cover') else '오늘 트리에'}<br><em>칭찬쪽지 {D['count']}장</em>이<br>걸렸어요</h1><p class="sub">서로 눌러 준 공감 {D['likes']}번 🎄</p></div>
<div class="foot" style="z-index:100;text-shadow:0 2px 8px rgba(0,0,0,.6)">knitup 뜨개동네 · 산타마을</div></div>""",
         f"""<div class="s" style="background-image:url({bg2})"><div class="tag">오늘의 공감왕 쪽지</div><h1 style="font-size:64px">이웃들이 가장 많이<br>공감했어요</h1>
<div style="margin-top:80px">{note(top['t'], top['p'], top['d'], top.get('lk',0), 720, 124 if len(top['t'])<=16 else 96 if len(top['t'])<=30 else 76, -3, 9 if len(top['t'])<=16 else 12)}</div><div class="foot">knitup 뜨개동네 · 산타마을</div></div>""",
         f"""<div class="s" style="background-image:url({bg1})"><div class="tag">오늘 걸린 쪽지들</div><h1 style="font-size:60px">다들 이렇게<br>스스로를 칭찬했어요</h1>
<div class="grid">{''.join(note(n['t'], n['p'], n['d'], n.get('lk',0), 420, 58 if len(n['t'])<=30 else 46, r, 11 if len(n['t'])<=30 else 14) for n, r in zip(four, [-3, 3, 2, -2]))}</div><div class="foot">knitup 뜨개동네 · 산타마을</div></div>""",
         f"""<div class="s" style="background-image:url({bg2})"><div class="tag">아직 안 거셨나요?</div><div class="big">올해 수고한 <em>나에게</em><br>한마디 걸어 주세요</div>
<p class="lead2">거창하지 않아도 괜찮아요.<br>한 해를 버틴 것만으로도 칭찬받을 일이에요.</p>
<div style="margin-top:44px"><div class="note blank" style="width:700px;background:#FFFFFF;transform:rotate(-2deg)"><i class="pin"></i><i class="sk">{SK[0]}</i><p style="font-size:78px">올해 수고한 나에게<br>칭찬 한마디<span class="cursor"></span></p></div></div>
<div class="steps"><div><i>1</i><span>앱 아래</span><span class="k">뜨개 마을</span></div><div><i>2</i><span>큰 트리 앞</span><span class="k">칭찬쪽지 달기</span></div></div>
<div class="foot">쪽지를 걸면 스탬프 미션도 하나 완료 🎁</div></div>"""]
    css = CSS()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, s in enumerate(S, 1):
            pg.set_content(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{s}</body></html>')
            pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(out, f'{i}.jpg'), type='jpeg', quality=86)
        b.close()
    print('공감왕:', top['t']); print('쪽지 4장:', [n['t'] for n in four])
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
