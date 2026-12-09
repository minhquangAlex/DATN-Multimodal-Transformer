"""Chụp giao diện demo cho báo cáo (cần demo đang chạy ở cổng 8501). Dùng Edge headless qua DevTools."""
import asyncio
import base64
import json
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from tornado.websocket import websocket_connect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/final/assets'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

# vị trí (so với đầu trang) của phần tử đầu tiên có nội dung bắt đầu bằng chuỗi cho trước
TOP = '''(() => {{const e=[...document.querySelectorAll('.step,.hero,h5,p,button,summary')]
  .find(x=>x.offsetParent && x.textContent.trim().startsWith({text}));
  return e ? e.getBoundingClientRect().top + document.querySelector('[data-testid="stMain"]').scrollTop : null}})()'''
CLICK = '''[...document.querySelectorAll('button')].find(x=>x.offsetParent && x.textContent.trim().endsWith({text})).click()'''
SIDES = '''(() => {{const r=document.querySelector('.block-container .hero').getBoundingClientRect();
  return [r.left, r.width]}})()'''


async def main():
    profile = tempfile.mkdtemp(prefix='datn-edge-')
    browser = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', '--remote-debugging-port=9333',
                                f'--user-data-dir={profile}', '--no-first-run', 'about:blank'])
    try:
        for _ in range(40):
            try:
                pages = json.load(urllib.request.urlopen('http://127.0.0.1:9333/json'))
                break
            except OSError:
                time.sleep(0.5)
        url = next(p for p in pages if p['type'] == 'page')['webSocketDebuggerUrl']
        socket = await websocket_connect(url, max_message_size=50_000_000)
        counter = 0

        async def call(method, **params):
            nonlocal counter
            counter += 1
            await socket.write_message(json.dumps({'id': counter, 'method': method, 'params': params}))
            while True:
                message = json.loads(await socket.read_message())
                if message.get('id') == counter:
                    return message.get('result', {})

        async def js(expression):
            return (await call('Runtime.evaluate', expression=expression, returnByValue=True))['result'].get('value')

        async def top(text):
            return await js(TOP.format(text=json.dumps(text)))

        async def shot(name, y0, y1):
            x, width = sides
            data = await call('Page.captureScreenshot', format='png',
                              clip={'x': x - 8, 'y': y0, 'width': width + 16, 'height': y1 - y0, 'scale': 1})
            (OUT / name).write_bytes(base64.b64decode(data['data']))
            print(name, round(y1 - y0))

        await call('Emulation.setDeviceMetricsOverride', width=1100, height=3200, deviceScaleFactor=2, mobile=False)
        await call('Page.navigate', url='http://localhost:8501')
        for _ in range(90):
            await asyncio.sleep(2)
            if await top('Xem số chi tiết'):
                break
        await asyncio.sleep(5)
        sides = await js(SIDES.format())
        await shot('demo_select.png', await top('🛍️') - 8, await top('2Chọn tình huống') - 12)
        await js(CLICK.format(text=json.dumps('Còn 3 tuần')))
        await asyncio.sleep(7)
        await shot('demo_forecast.png', await top('2Chọn tình huống') - 8, await top('Xem số chi tiết') - 20)
        await js(CLICK.format(text=json.dumps('Kết quả toàn tập test')))
        await asyncio.sleep(6)
        await shot('demo_summary.png', await top('Chấm điểm') - 12, await top('Nguồn số') - 8)
        await js(CLICK.format(text=json.dumps('Bảng số')))
        await asyncio.sleep(6)
        await shot('demo_overall.png', await top('Đang xem') - 8, await top('MAE; ô xanh') + 40)
    finally:
        browser.terminate()


asyncio.run(main())
