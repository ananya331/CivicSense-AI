"""Optional local Chrome smoke test. No real reviews, aliases or road photos."""

import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import psutil
import websocket
from PIL import Image, ImageDraw
from tornado.httpserver import HTTPServer
from tornado.netutil import bind_sockets

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml import review
from ml.review_web import State, app


def pattern(row):
    picture = Image.new("RGB", (720, 720), "#37485a")
    draw = ImageDraw.Draw(picture)
    for i in range(0, 720, 60):
        draw.line((0, i, 720, i), fill="#495869")
        draw.line((i, 0, i, 720), fill="#495869")
    draw.rectangle((60, 50, 180, 160), fill="#212d3b")
    draw.text((360, 360), "UI TEST ONLY", anchor="mm", font_size=34)
    return picture


def browser(url, code, profile):
    chrome = Path(os.environ["ProgramFiles"]) / "Google/Chrome/Application/chrome.exe"
    proc = subprocess.Popen(
        [
            str(chrome),
            "--headless=new",
            "--no-first-run",
            "--disable-background-networking",
            "--disable-sync",
            "--remote-debugging-port=0",
            "--user-data-dir=" + str(profile),
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        marker = profile / "DevToolsActivePort"
        for _ in range(150):
            if marker.exists():
                break
            time.sleep(0.1)
        port = int(marker.read_text().splitlines()[0])
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/json/list", timeout=5
        ) as response:
            page = next(p for p in json.load(response) if p["type"] == "page")
        sock = websocket.create_connection(
            page["webSocketDebuggerUrl"], timeout=10, suppress_origin=True
        )
        counter = 0

        def call(method, **params):
            nonlocal counter
            counter += 1
            sock.send(json.dumps(dict(id=counter, method=method, params=params)))
            while True:
                msg = json.loads(sock.recv())
                if msg.get("id") == counter:
                    assert "error" not in msg, msg
                    return msg["result"]

        def js(code):
            data = call(
                "Runtime.evaluate",
                expression=code,
                returnByValue=True,
                awaitPromise=True,
            )
            if "exceptionDetails" in data:
                raise RuntimeError(data["result"].get("description"))
            return data["result"].get("value")

        def wait(condition):
            for _ in range(120):
                if js(condition):
                    return
                time.sleep(0.06)
            raise RuntimeError(
                "Timeout "
                + condition
                + " "
                + str(js("document.querySelector('#message')?.textContent"))
            )

        def capture(name):
            if "--screenshots" in sys.argv:
                dest = Path("docs/vision") / ("fixture-" + name + ".png")
                data = call("Page.captureScreenshot", format="png")
                dest.write_bytes(base64.b64decode(data["data"]))

        print(call("Browser.getVersion")["product"])
        call("Page.navigate", url=url)
        wait(
            "document.querySelector('#login')?.hidden===false && document.querySelector('#busy').hidden"
        )
        js(
            "document.querySelector('#code').value="
            + json.dumps(code)
            + ";document.querySelector('#signin button').click()"
        )
        wait(
            "document.querySelector('#position').textContent.length && document.querySelector('#busy').hidden"
        )
        for w, h in [
            (320, 568),
            (360, 800),
            (375, 812),
            (430, 932),
            (390, 844),
            (844, 390),
            (768, 1024),
            (1024, 768),
            (1440, 900),
        ]:
            call(
                "Emulation.setDeviceMetricsOverride",
                width=w,
                height=h,
                deviceScaleFactor=1,
                mobile=w < 1100,
            )
            time.sleep(0.12)
            layout = js(
                "[document.documentElement.scrollWidth,innerWidth,document.querySelector('canvas').clientWidth,document.querySelectorAll('.option').length]"
            )
            assert layout[0] <= layout[1] and layout[2] > 0 and layout[3] == 5, layout
            assert js(
                "Array.from(document.querySelectorAll('button,.option,summary')).every(el=>!el.offsetWidth || el.offsetHeight>=44)"
            )
            wait(
                "canvas.width===canvas.clientWidth && canvas.height===canvas.clientHeight && canvas.height>100"
            )
            print(w, h, layout)
            if w == 390:
                js("window.scrollTo(0,0)")
                call(
                    "Emulation.setEmulatedMedia",
                    features=[dict(name="prefers-color-scheme", value="light")],
                )
                capture("phone")
            if w == 375:
                js(
                    "document.querySelector('#note').value='लंबा विवरण বাংলা দীর্ঘ বিবরণ'.repeat(8)"
                )
                assert js(
                    "['विवरण','বাংলা'].every(word=>document.querySelector('#note').value.includes(word))"
                )
                assert js("document.documentElement.scrollWidth<=innerWidth")
                js("document.querySelector('#note').value=''")
            if w == 390:
                call(
                    "Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=2
                )
                cy = js(
                    "document.querySelector('canvas').getBoundingClientRect().top + 90"
                )
                for kind, points in [
                    ("touchStart", [150, 230]),
                    ("touchMove", [115, 265]),
                    ("touchEnd", []),
                    ("touchStart", [150]),
                    ("touchMove", [200]),
                    ("touchEnd", []),
                ]:
                    call(
                        "Input.dispatchTouchEvent",
                        type=kind,
                        touchPoints=[
                            dict(x=p, y=cy, id=i + 1) for i, p in enumerate(points)
                        ],
                    )
                wait("scale>1 && x>20")
                js("fit()")
                print("Simulated pinch and pan passed.")
        js("document.querySelector('#action').click()")
        wait("!waiting && !document.querySelector('#message').hidden")
        assert js("document.querySelector('#message').textContent.includes('Choose')")
        js(
            "window.confirm=()=>false;document.querySelector('.option input').click();document.querySelector('#next').click()"
        )
        assert js("dirty && !waiting && state.index===0")
        js("window.confirm=()=>true")
        js("canvas.focus()")
        call("Input.dispatchKeyEvent", type="keyDown", key="+")
        assert js("scale>1 && canvas.matches(':focus-visible')")
        js("fit()")
        js(
            "document.querySelector('#full').click();document.querySelector('#plus').click()"
        )
        assert js(
            "document.querySelector('#stage').classList.contains('expanded') && scale>1"
        )
        js(
            "document.querySelector('#full').click();document.querySelector('#next').click()"
        )
        wait("state.index===1 && !waiting")
        assert js(
            "document.querySelector('#resume').click();waiting && !document.querySelector('#busy').hidden && document.querySelector('#work').inert"
        )
        wait("state.index===0 && !waiting")
        js(
            "document.querySelector('.option input').click();document.querySelector('#action').click()"
        )
        wait("visible && !waiting")
        call(
            "Emulation.setEmulatedMedia",
            features=[dict(name="prefers-color-scheme", value="dark")],
        )
        capture("desktop")
        js("document.querySelector('#show').click()")
        assert js("!visible")
        js("document.querySelector('#action').click()")
        wait("state.count===1 && !waiting")
        assert js("!document.querySelector('#saved').hidden")
        js(
            "document.querySelector('.option input').click();document.querySelector('#action').click()"
        )
        wait("visible && !waiting")
        js("document.querySelector('#action').click()")
        wait(
            "state.count===2 && !waiting && !document.querySelector('#finished').hidden"
        )
        js("document.querySelector('#restart').click()")
        wait("state.index===0 && !waiting")
        js("document.querySelector('#logout').click()")
        wait("!waiting && !document.querySelector('#login').hidden")
        print(
            "Sign-in, navigation, full window, zoom, reveal, toggle, save, resume and logout passed."
        )
        sock.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)


async def main():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        db = review.database(root)
        rows = [
            dict(
                id=f"fixture-{i}",
                split="train",
                boxes=[["D40", 60, 50, 180, 160]],
                jpg="test",
                xml="test",
                split_hash="test",
            )
            for i in range(4)
        ]
        sockets = bind_sockets(0, "127.0.0.1")
        origin = f"http://127.0.0.1:{sockets[0].getsockname()[1]}"
        state = State(
            db, rows, "ui-fixture", origin, photo=pattern, partner="partner-fixture"
        )
        server = HTTPServer(app(state))
        server.add_sockets(sockets)
        try:
            await asyncio.to_thread(browser, origin + "/", state.code, root / "profile")
            assert len(review.latest(db, state.alias)) == 2
            print(
                "Fixture server Python RSS MiB",
                round(psutil.Process().memory_info().rss / 2**20, 1),
            )
        finally:
            server.stop()
            db.close()


if __name__ == "__main__":
    asyncio.run(main())
