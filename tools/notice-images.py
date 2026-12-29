# 콘솔에서 올린 공지 그림(공개 보관함 posts/notices/)을 images/ 로 복사한다 — 앱 안 공지 글은 홈페이지 images/ 의 그림만 보여 주기 때문.
import json, os, re, urllib.request
src = open(os.path.join(os.path.dirname(__file__), 'meetup-cards', 'make_cards.py'), encoding='utf-8').read()
KEY = re.search(r"^KEY\s*=\s*['\"]([^'\"]+)", src, re.M).group(1)   # 앱에 공개된 publishable 키와 같은 것
B = 'https://thfcrodfaitzrzlrxyir.supabase.co'
def get(url, data=None):
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'}), timeout=60).read()
for n in json.loads(get(B + '/rest/v1/rpc/notice_image_queue', b'{}')):
    p = 'images/' + n
    if not re.fullmatch(r'up-[a-z0-9-]+\.jpg', n) or os.path.exists(p): continue
    d = get(f'{B}/storage/v1/object/public/posts/notices/{n}')
    if d[:2] != b'\xff\xd8' or len(d) > 5_242_880: print('건너뜀', n); continue
    open(p, 'wb').write(d); print('받음', n)
