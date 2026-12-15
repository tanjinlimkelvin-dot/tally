"""Appearance picker QA against a FRESH local test DB (claims it with the QA setup token).
Start worker with SETUP_TOKEN_HASH for QA_SETUP_TOKEN, migrate local D1 first. Never point at a real ledger."""
import os, uuid
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('QA_URL', 'http://127.0.0.1:8788')
TOKEN = os.environ.get('QA_SETUP_TOKEN', 'local-qa-bootstrap-not-production')
PASSWORD = 'QA only! ' + uuid.uuid4().hex[:12]
BG = "getComputedStyle(document.body).backgroundColor"
META = "[...document.querySelectorAll('meta[name=theme-color]')].map(m => m.content)"
LIGHT, DARK = 'rgb(242, 242, 247)', 'rgb(0, 0, 0)'

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('QA_CHROME', '/usr/bin/google-chrome'))
    errors = []
    first = b.new_context(viewport={'width': 390, 'height': 800}, service_workers='block')
    p = first.new_page(); p.set_default_timeout(8000); p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(BASE + '/#setup=' + TOKEN); p.wait_for_selector('#owner-password')
    p.fill('#owner-password', PASSWORD); p.fill('#confirm-password', PASSWORD); p.keyboard.press('Enter')
    p.wait_for_selector('#theme')
    cookies = first.cookies(); first.close()

    for width, system in [(320, 'light'), (390, 'dark'), (1200, 'light')]:
        ctx = b.new_context(viewport={'width': width, 'height': 800}, is_mobile=width < 500, has_touch=True,
                            color_scheme=system, reduced_motion='reduce', service_workers='block')
        ctx.add_cookies(cookies)
        p = ctx.new_page(); p.set_default_timeout(8000); p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto(BASE + '/')
        pick = p.get_by_label('Appearance')
        expect(pick).to_have_value('auto')
        sys_bg = DARK if system == 'dark' else LIGHT
        assert p.evaluate(BG) == sys_bg, (system, p.evaluate(BG))
        other = 'light' if system == 'dark' else 'dark'
        pick.select_option(other)
        other_bg = LIGHT if other == 'light' else DARK
        assert p.evaluate(BG) == other_bg
        assert set(p.evaluate(META)) == {'#f2f2f7' if other == 'light' else '#000000'}
        p.reload()
        expect(p.get_by_label('Appearance')).to_have_value(other)
        assert p.evaluate(BG) == other_bg, 'forced theme survives reload'
        box = p.locator('#theme').bounding_box()
        assert box['width'] >= 44 and box['height'] >= 44 and box['x'] + box['width'] <= width, box
        assert p.evaluate('document.documentElement.scrollWidth') <= width
        if width == 390: p.screenshot(path=os.environ.get('QA_SHOT', '/tmp') + f'/cloud-{other}-on-{system}.png')
        p.get_by_label('Appearance').select_option('auto')
        assert p.evaluate(BG) == sys_bg and p.evaluate("localStorage.getItem('appearance')") is None
        ctx.close()
    b.close()
    assert not errors, errors
print('Theme QA PASS: Auto / Light / Dark, reload, 320–1200px, theme-color')
