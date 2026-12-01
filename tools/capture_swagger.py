"""Снимки настоящего Swagger UI. Требуется запущенный сервер и доступ к CDN."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from cases import CASES

parser = argparse.ArgumentParser()
parser.add_argument('--url', default='http://127.0.0.1:8000')
parser.add_argument('--out', default='screenshots')
args = parser.parse_args()
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1400, 'height': 900})
    for key, method, path, params, expected, body in CASES:
        page.goto(args.url.rstrip('/') + '/docs')
        page.locator('.opblock').first.wait_for(timeout=30000)
        block = page.locator('.opblock').filter(has=page.locator(f'.opblock-summary-path[data-path="{path}"]')).filter(has=page.get_by_text(method, exact=True)).first
        block.locator('.opblock-summary').click()
        block.get_by_role('button', name='Try it out', exact=True).click()
        for name, value in params.items():
            block.locator('tr').filter(has=page.locator('.parameter__name').get_by_text(name, exact=True)).locator('input').fill(value)
        if body is not None:
            block.locator('textarea').fill(json.dumps(body, ensure_ascii=False, indent=2))
        block.get_by_role('button', name='Execute', exact=True).click()
        code = block.locator('.live-responses-table .response-col_status').first
        code.wait_for(timeout=20000)
        actual = code.inner_text().strip()
        assert actual == str(expected), (key, actual, expected)
        block.screenshot(path=str(out / f'{key}.png'), timeout=20000)
        print(f'{key}: {method} {path} -> {actual}')
    browser.close()
