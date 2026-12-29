"""Optional loopback preview with HTTP byte range support."""
from pathlib import Path
from aiohttp import web
site=Path(__file__).resolve().parents[1]
app=web.Application()
async def index(request):
 return web.Response(content_type='text/html',text=(site/'index.html').read_text().replace('<script>', '<script>window.previewOnly=true;',1))
app.router.add_get('/',index)
for folder in ('assets','audio'):
 app.router.add_static('/'+folder+'/',site/folder)
web.run_app(app,host='127.0.0.1',port=8080)
