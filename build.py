import json, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(os.path.join(HERE,'site-structure.json')))
REPO = "https://github.com/hossamtawfek666/drosi-arabic/releases/download/videos-v1/"
counts = {'hosted':0,'pending':0,'blocked':0}
secs = []
for L in s['lessons']:
    cards = []
    for p in L['parts']:
        t = html.escape(p['title'])
        if p['status'] == 'hosted':
            counts['hosted'] += 1
            body = '<video controls preload="none" playsinline src="%s%s"></video>' % (REPO, p['file'])
        elif p['status'] == 'cdn-blocked':
            counts['blocked'] += 1
            body = '<div class="na">السيرفر رافض ينزّل الجزء ده دلوقتي - هيترفع هنا أول ما يشتغل</div>'
        else:
            counts['pending'] += 1
            body = '<div class="na">الجزء ده لسه مش مرفوع - هيتضاف هنا أول ما يبقى جاهز</div>'
        cards.append('<div class="pcard"><div class="pt">%d. %s</div>%s</div>' % (p['n'], t, body))
    secs.append('<section class="lesson"><h2>%s</h2><div class="cards">%s</div></section>' % (html.escape(L['title']), ''.join(cards)))

css = """<style>
:root{--cream:#fafaf3;--ink:#232830;--ink-2:rgba(35,40,48,0.62);--green:#2f4526;--lime:#d3e87a;--white:#fff;--line:rgba(35,40,48,0.14)}
*{box-sizing:border-box}html,body{margin:0;background:var(--cream);color:var(--ink);font-family:system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif;font-size:15px;line-height:1.8}
.hdr{padding:34px 16px 10px;text-align:center;background:linear-gradient(155deg,#22371f 0%,#2f4526 52%,#3d5a2d 100%);color:#fff;border-radius:0 0 24px 24px}
.hdr h1{font-size:26px;margin:0 0 6px}.hdr p{margin:0;color:rgba(255,255,255,.82);font-size:14px}
.hdr .cnt{margin-top:10px;font-size:13px;color:var(--lime)}
.wrap{max-width:1080px;margin:0 auto;padding:24px 16px 60px}
.lesson{margin:28px 0 8px}.lesson h2{font-size:20px;margin:0 0 12px;color:var(--green)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.pcard{background:var(--white);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.pcard .pt{padding:10px 14px;font-weight:700;font-size:14px}
.pcard video{display:block;width:100%;aspect-ratio:534/300;background:#000}
.pcard .na{padding:14px;font-size:13px;color:var(--ink-2)}
.note{background:var(--white);border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:13px;color:var(--ink-2);margin:0 0 18px}
</style>"""

head = ('<!doctype html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>' + html.escape(s['site']) + '</title>\n'
        '<meta name="description" content="' + html.escape(s['scope']) + ' - جودة 300p">\n'
        '<meta name="theme-color" content="#2f4526">\n<meta name="robots" content="noindex, nofollow">\n'
        + css + '\n</head>\n')

_c = ['%d جزء جاهز' % counts['hosted']]
if counts['pending']:
    _c.append('%d لسه مش مرفوع' % counts['pending'])
if counts['blocked']:
    _c.append('%d السيرفر رافض ينزّله' % counts['blocked'])
cnt_line = ' · '.join(_c)
hdr = ('<div class="hdr"><h1>' + html.escape(s['site']) + '</h1>'
       '<p>' + html.escape(s['scope']) + ' · جودة 300p</p>'
       '<div class="cnt">%s</div></div>' % cnt_line)

note = ''
if counts['blocked']:
    note = ('<p class="note">الأجزاء اللي مكتوب عليها إن السيرفر رافض ينزّلها: المشكلة من سيرفر المنصة نفسه '
            'مش من الصفحة، والملف مش موجود عندي. بتتجرب تاني كل شوية، وأول ما تنزل بتتضاف هنا على طول.</p>')
pdf_note = ('<p class="note">17 ملف في محاضرات 13 و14 و15، السيرفر رافض ينزّلهم، وأول ما يوصلوا بيتضافوا هنا.</p>')
out = head + '<body>\n' + hdr + '<div class="wrap">' + note + pdf_note + ''.join(secs) + '</div>\n</body></html>\n'
open(os.path.join(HERE,'index.html'),'w',encoding='utf-8').write(out)
print(counts, len(out))
