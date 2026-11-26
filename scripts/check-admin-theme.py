import json
from pathlib import Path
from playwright.sync_api import sync_playwright

# UI-only fixtures: never authenticate or mutate production data.
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
    page = browser.new_page()
    def api(route):
        path = route.request.url
        data = {'admin': {'role': 'owner'}} if path.endswith('/me') else {'attention': {}, 'plans': [], 'vouchers': []}
        route.fulfill(status=200, content_type='application/json', body=json.dumps(data))
    page.route('https://api.artstudionala.com/**', api)
    for width in [1440, 820, 390, 360]:
        page.set_viewport_size({'width': width, 'height': 900})
        page.goto('http://localhost:4327/admin/', wait_until='networkidle')
        page.locator('#app').wait_for(state='visible')
        if width < 800:
            page.locator('.admin-menu > summary').click()
        assert page.locator('[data-view="plans"]').is_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Overflow {width}'
        header = page.locator('.site-header').bounding_box()
        main = page.locator('main').bounding_box()
        assert main['x'] < 100, f'Old sidebar offset {width}'
        assert page.locator('.site-header').evaluate('(el)=>getComputedStyle(el).position') == 'sticky'
        page.screenshot(path=f'/tmp/nala-admin-{width}.png', full_page=True)
        print(f'PASS admin {width}px, header {header["width"]}px')
    for path in ['pengajar', 'operasional', 'produk/edit', 'kursus/edit', 'materi/edit']:
        page.goto('http://localhost:4327/admin/'+path+'/', wait_until='networkidle')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), path
        assert page.locator('.site-header').evaluate('(el)=>getComputedStyle(el).position') == 'sticky', path
        print('PASS', path)
    browser.close()
