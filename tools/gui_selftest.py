"""Startet Lumen wirklich (WebView2) und prüft die Oberfläche von innen. Für GitHub Actions unter Windows."""
import json
import os
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("APPDATA", os.path.join(ROOT, "_selftest_appdata"))

import webview  # noqa: E402

import app  # noqa: E402

CHECK_JS = r"""
window.__selftest = null;
(async () => {
  const out = {};
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  for (let i = 0; i < 40 && !booted; i++) await wait(250);
  out.backend = !!backend; out.games = state.games.length; out.view = state.view;
  out.settings = (await api('get_settings')).version;
  goView('shop'); await wait(6000);
  out.shopResults = (shop.data && shop.data.results || []).length;
  out.sources = (shop.data && shop.data.sources || []).map((s) => s.name + ':' + (s.ok ? 'ok' : s.error));
  out.freeRow = (shop.free && shop.free.results || []).length;
  const first = shop.data && shop.data.results && shop.data.results[0];
  if (first) { openDeal(first.key); await wait(6000); out.dealOffers = document.querySelectorAll('#dm-offers .offer').length; out.dealPerf = !!document.querySelector('#dm-perf .perf-panel'); }
  goView('home'); await wait(500);
  out.system = (await api('system_info')).profile;
  out.errors = window.__errs || [];
  window.__selftest = JSON.stringify(out);
})().catch((e) => { window.__selftest = JSON.stringify({ crash: String(e) }); });
"""


def run():
    api = app.Api()
    win = webview.create_window("Lumen Selbsttest", url=str(app.winutil.APP_DIR / "ui" / "index.html"), js_api=api,
                                width=1300, height=850)
    api._window = win

    def drive():
        time.sleep(6)
        try:
            win.evaluate_js("window.__errs=[];addEventListener('error',e=>__errs.push(String(e.message)));")
            win.evaluate_js(CHECK_JS)
            res = None
            for _ in range(60):
                time.sleep(1)
                res = win.evaluate_js("window.__selftest")
                if res:
                    break
            print(f"::notice title=GUI-Selbsttest::{res}", flush=True)
            data = json.loads(res) if isinstance(res, str) else res
            if not data.get("backend") or data.get("errors"):
                print(f"::error title=GUI-Selbsttest::Problem: {res}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"::error title=GUI-Selbsttest::{type(exc).__name__}: {exc}", flush=True)
        finally:
            win.destroy()

    threading.Thread(target=drive, daemon=True).start()
    webview.start(http_server=True)


if __name__ == "__main__":
    run()
