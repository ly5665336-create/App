"""Packs the real screens and a stand-in for the server into one page: preview/index.html."""
import base64, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); P = lambda n: os.path.join(H, "../public", n)
read = lambda p: open(p, encoding="utf-8").read()
app, store, html = read(P("app.js")), read(P("store.js")), read(P("index.html"))
def swap(s, a, b, n=1):
    assert s.count(a) >= n, a; return s.replace(a, b)
app = re.sub(r"^import .*\n", "", app, flags=re.M)
app, n = re.subn(r"/i/\$\{([^}]+)\}/(?:\$\{[^}]+\}|[tmo])", r"${src(\1)}", app); assert n >= 6
app = swap(app, "history.state?.in", "trail.length > 1"); app = swap(app, "history.back()", "place.back()")
app = re.sub(r"addEventListener\('hashchange'.*\n", "", app); app = swap(app, " history.scrollRestoration = 'manual';", "")
app = re.sub(r"if \('serviceWorker'.*\n", "", app)
app = app.replace("location.hash", "place.hash").replace("location.replace", "place.replace").replace("sessionStorage", "ss_").replace("localStorage", "ls_").replace("caches.", "")
app = swap(app, "const share = async (url, title) => {", "const share = async (url, title) => { return toast('في التطبيق الحقيقي بيتشارك رابط خفيف');")
helpers = store[store.index("async function shrink"):].replace("export ", "")
pics = subprocess.run(["node", H + "/pictures.cjs"], check=True, capture_output=True, text=True, timeout=60).stdout.strip()
js = read(P("icons.js")).replace("export ", "") + read(H + "/demo.js").replace("PICTURES", pics, 1) + helpers + app
js += "\ndocument.getElementById('entry').addEventListener('click', async () => { await api('/logout', {}).catch(() => {}); setMe(null); go('welcome'); });\n"
font = base64.b64encode(open(P("alexandria.woff2"), "rb").read()).decode()
css = read(P("app.css")).replace("/alexandria.woff2", "data:font/woff2;base64," + font) + "#note{max-width:520px;margin:auto;display:flex;gap:12px;align-items:center;padding:8px 16px;font-size:13px;background:var(--soft)}#note button{font-weight:700;text-decoration:underline;min-height:44px;flex:none}\n@media(min-width:760px){html{background:var(--soft)}body{background:none}#app{background:var(--bg);min-height:calc(100dvh - 60px)}}\n"
sprite = re.search(r"<svg style=.*?</defs></svg>", html, re.S).group(0); body = html[html.index('<div id="app">'):html.index("<noscript>")]
open(H + "/index.html", "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>جرّب تطبيق ضُلّنا</title>
<meta name="claude:search" content="Try-out of ضُلّنا, an Arabic social app for Sudanese artists, photographers and writers. The app's real screens run with sample people and works: browse the feed, give an opinion, publish a photo or text, join a written group talk, answer messages, change settings and dark mode. Nothing is sent anywhere. Green and cream, for phones.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
{css}</style></head><body>{sprite}
<div id="note"><span class="sp">نسخة للتجربة: الناس والأعمال أمثلة، والبتضيفه بيتمسح لما تقفل الصفحة.</span><button id="entry">شاشات الدخول</button></div>
{body}<script type="module">
{js}</script></body></html>
''')
