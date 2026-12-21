"""Check the real portfolio pages in Chrome, offline and without a server."""

from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://kevintea.github.io"
PAGES = {
    "/": ("en", "/es/", "#work", "#method", "#connect"),
    "/es/": ("es", "/", "#trabajo", "#metodo", "#contacto"),
}


def serve_local(route):
    url = urlsplit(route.request.url)
    if url.netloc != "kevintea.github.io":
        return route.abort()
    file = ROOT / url.path.lstrip("/")
    if url.path.endswith("/"):
        file /= "index.html"
    if file.resolve().is_relative_to(ROOT) and file.is_file():
        return route.fulfill(path=file)
    route.fulfill(status=404, path=ROOT / "404.html")


def check_page(page, path, width):
    language, peer, work, method, contact = PAGES[path]
    page.set_viewport_size({"width": width, "height": 850})
    page.goto(ORIGIN + path)
    assert page.locator("html").get_attribute("lang") == language
    assert page.locator("h1").inner_text().strip() == "Kevin Tea"
    assert page.locator(".role").inner_text().strip() == "Quality Engineer"
    assert page.locator("h1").evaluate(
        "el => el.offsetHeight <= Math.ceil(parseFloat(getComputedStyle(el).lineHeight))"
    )
    assert page.locator("main img").evaluate_all(
        "images => images.length && images.every(img => img.naturalWidth > 0)"
    )
    assert page.locator("html").evaluate("el => el.scrollWidth <= el.clientWidth")
    for anchor in (work, method, contact):
        assert page.locator(anchor).count() == 1, anchor
    for link in page.locator('a[href^="#"]').all():
        assert page.locator(link.get_attribute("href")).count() == 1
    assert page.locator(f'nav a[href="{contact}"]').is_visible()
    assert page.locator('a[href="https://www.linkedin.com/in/kevintea/"]').first.is_visible()
    assert page.locator('a[href="https://github.com/kevintea"]').first.is_visible()
    assert page.locator('a[href*="registro.spec.ts#L46"]').is_visible()
    workflows = page.locator(f"{work} .workflows")
    assert workflows.is_visible(), "Personal workflows should lead the work section"
    for name in ("Portable Work Method", "Portable QA Harness"):
        assert workflows.get_by_role("heading", name=name).is_visible(), name
    workflow_text = workflows.inner_text()
    for tool in ("Codex", "Gentle AI", "Engram", "Claude Code", "OpenCode"):
        assert tool in workflow_text, tool

    cases = page.locator(f"{work} article")
    assert cases.count() == 2
    assert not page.locator("body").evaluate(r"el => el.innerText.includes('\\n')")
    a11y = "#accesibilidad" if language == "es" else "#accessibility"
    page.locator(f'main a[href="{a11y}"]').click()
    expect(page.locator(f"{a11y} h2")).to_be_in_viewport()
    accessibility = page.locator(a11y).inner_text()
    assert "a11y" in accessibility.lower()
    keyboard = "teclado" if language == "es" else "keyboard"
    for practice in ("axe", "Lighthouse", keyboard):
        assert practice in accessibility, practice
    goal = "Quiero profundizar" if language == "es" else "I want to deepen"
    assert any(goal in line and "WCAG" in line for line in accessibility.splitlines())
    hobby = "trekking" if language == "es" else "hike"
    assert hobby in page.locator(".about").inner_text()
    label = "Simulated" if language == "en" else "simulado"
    for case in cases.all():
        assert label in case.inner_text()
    heuristic = "heurística" if language == "es" else "heuristic"
    assert heuristic in cases.first.inner_text().lower()
    assert "mutation testing" in cases.last.inner_text().lower()
    assert not page.locator('a[href^="mailto:"], a[href^="tel:"]').count()
    for section in page.locator("details").all():
        summary = section.locator("summary")
        summary.focus()
        if section.get_attribute("open") is None:
            page.keyboard.press("Enter")
        assert section.locator("p").first.is_visible()
        page.keyboard.press("Enter")
        assert not section.locator("p").first.is_visible()
    page.locator(f'main a[href="{work}"]').first.click()
    assert page.url == ORIGIN + path + work
    expect(workflows.locator("h2")).to_be_in_viewport()
    assert page.locator(work).bounding_box()["y"] >= page.locator("header").bounding_box()["height"]
    page.locator(f'nav a[href="{contact}"]').click()
    assert page.url == ORIGIN + path + contact
    expect(page.locator(f"{contact} a").first).to_be_in_viewport()
    theme = page.get_by_role("checkbox")
    before = page.locator("body").evaluate("el => getComputedStyle(el).backgroundColor")
    theme.focus()
    page.keyboard.press("Space")
    assert theme.is_checked()
    expect(page.locator("body")).not_to_have_css("background-color", before)
    page.locator(f'nav a[href="{peer}"]').click()
    assert page.url == ORIGIN + peer
    assert page.locator("html").get_attribute("lang") == PAGES[peer][0]


def check_legacy(page):
    page.goto(ORIGIN + "/portfolio.html")
    page.wait_for_url(ORIGIN + "/#work")
    assert page.locator("#work").is_visible()
    page.goto(ORIGIN + "/404.html")
    page.get_by_role("link", name="Return home").click()
    assert page.url == ORIGIN + "/"


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(reduced_motion="reduce")
        page.set_default_timeout(4000)
        page.route("**/*", serve_local)
        for path in PAGES:
            for width in (320, 390, 768, 1440):
                check_page(page, path, width)
                print(f"{path} at {width}px OK")
        check_legacy(page)
        print("Legacy links OK")
        browser.close()
