# 모임 공지 카드 그림 자동 생성 (2026-12-16 대표 — Studio 세션)
# 서버 meetup_card_queue() 가 주는 모임마다 images/meetup-<모임 id>.jpg 를 만든다(이미 있으면 건너뜀). 앱은 images/ 바로 아래 그림만 보여 줌 — 하위 폴더에 넣지 말 것(2026-12-30)
#  - 그림: 주최자가 모임 글에 올린 첫 사진(1020×714로 맞춤) + 오른쪽 위 반투명 판 위 흰 지도 + 빨간 점 + 지역 이름
#  - 서울 안이면 서울 지도, 밖이면 전국 지도 / 사진이 없으면 짙은 올리브 바탕에 큰 지도
# 사용: python tools/meetup-cards/make_cards.py [--check]  (--check = 만들 것이 있는지만 알려 줌, exit 1 이면 있음)
import json, math, os, sys, io, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'images')
API = 'https://thfcrodfaitzrzlrxyir.supabase.co/rest/v1/rpc/meetup_card_queue'
KEY = 'sb_publishable_lOC6sE1BIpj5JZPnpwPCpg_DxvVvT2y'   # 공개 키(앱에 들어 있는 것과 같음)
W, H = 1020, 714
FONT = next((p for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
                         '/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc'] if os.path.exists(p)), None)

def queue():
    req = urllib.request.Request(API, data=b'{}', method='POST',
        headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def todo():
    return [q for q in queue() if q.get('id') and q.get('lat') and not os.path.exists(os.path.join(OUT, 'meetup-' + q['id'] + '.jpg'))]

def area(r): return abs(sum(r[i][0]*r[i-1][1]-r[i-1][0]*r[i][1] for i in range(len(r))))/2

def make(q, P):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
    lng, lat = float(q['lng']), float(q['lat'])
    seoul = [r for p in P if p['name'].startswith('서울') for r in p['rings']]
    in_seoul = 126.76 <= lng <= 127.19 and 37.42 <= lat <= 37.71
    if in_seoul:
        xs = [c[0] for r in seoul for c in r]; ys = [c[1] for r in seoul for c in r]
        B = (min(xs)-.02, max(xs)+.02, min(ys)-.02, max(ys)+.02); rings = seoul
    else:
        B = (124.55, 129.65, 33.05, 38.65); rings = [r for p in P for r in p['rings'] if area(r) >= 0.004]
    LON0, LON1, LAT0, LAT1 = B; K = math.cos(math.radians((LAT0+LAT1)/2))
    photo = None
    if q.get('photo'):
        try:
            with urllib.request.urlopen(q['photo'], timeout=30) as r: photo = Image.open(io.BytesIO(r.read()))
            photo = ImageOps.exif_transpose(photo).convert('RGB')
        except Exception as e: print('사진 못 받음', q['id'], e); photo = None
    S = 3
    if photo:
        im = ImageOps.fit(photo, (W, H), Image.LANCZOS, centering=(0.5, 0.5)).convert('RGBA')
        if in_seoul: mw = 250; mh = round(mw*(LAT1-LAT0)/((LON1-LON0)*K))
        else: mh = 230; mw = round(mh*(LON1-LON0)*K/(LAT1-LAT0))
        pw, ph = mw+44, mh+86; px0, py0 = W-22-pw, 22
        blur = im.crop((px0, py0, px0+pw, py0+ph)).filter(ImageFilter.GaussianBlur(14))
        blur = Image.alpha_composite(blur, Image.new('RGBA', blur.size, (28, 36, 20, 130)))
        m = Image.new('L', blur.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw-1, ph-1), 22, fill=255)
        im.paste(blur, (px0, py0), m); ox, oy = px0+22, py0+18
        lab = (px0+pw/2, py0+ph-34, 25)
    else:
        im = Image.new('RGBA', (W, H), (63, 79, 34, 255))
        mh = 560
        mw = round(mh*(LON1-LON0)*K/(LAT1-LAT0))
        if mw > 620: mw = 620; mh = round(mw*(LAT1-LAT0)/((LON1-LON0)*K))
        ox, oy = W-60-mw, (H-mh)//2 - 20
        lab = (60, H-90, 44)
    def xy(lo, la): return ((ox+(lo-LON0)/(LON1-LON0)*mw)*S, (oy+(LAT1-la)/(LAT1-LAT0)*mh)*S)
    lay = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for r in rings: d.polygon([xy(*c) for c in r], fill=(255, 255, 255, 235))
    if not in_seoul:
        for r in rings: d.line([xy(*c) for c in r]+[xy(*r[0])], fill=(190, 200, 175, 255), width=2)
    x, y = xy(lng, lat); rr = (11 if photo else 16)*S
    d.ellipse((x-rr-4*S, y-rr-4*S, x+rr+4*S, y+rr+4*S), fill=(255, 255, 255, 255)); d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(200, 69, 58, 255))
    im = Image.alpha_composite(im, lay.resize((W, H), Image.LANCZOS))
    label = (q.get('label') or '').strip()
    if label and FONT:
        f = ImageFont.truetype(FONT, lab[2]); dr = ImageDraw.Draw(im)
        if photo: dr.text((lab[0], lab[1]), label, font=f, fill='white', anchor='mm')
        else: dr.text((lab[0], lab[1]), label, font=f, fill='white', anchor='ls')
    os.makedirs(OUT, exist_ok=True)
    im.convert('RGB').save(os.path.join(OUT, 'meetup-' + q['id'] + '.jpg'), quality=88)
    print('만듦', q['id'], label, '사진' if photo else '지도만')

if __name__ == '__main__':
    t = todo()
    if '--check' in sys.argv:
        print(len(t), '장 만들 것'); sys.exit(1 if t else 0)
    P = json.load(open(os.path.join(HERE, 'kr-provinces.json'), encoding='utf-8'))
    for q in t: make(q, P)
