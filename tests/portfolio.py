"""Check the real portfolio pages in Chrome, offline and without a server."""

from pathlib import Path
from urllib.parse import parse_qs, urlsplit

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


def check_psynaps(page, language):
    es = language == "es"
    founder = "Cofundador de Psynaps" if es else "Co-founder of Psynaps"
    hero = page.locator(".hero")
    assert founder in hero.inner_text()
    assert ("producción" if es else "release") in hero.locator(".hero-lede").inner_text()
    case = page.locator(".hero + #psynaps")
    assert case.count() == 1
    hero.locator(".button").press("Enter")
    assert page.url.endswith("#psynaps")
    expect(case.get_by_role("heading", name="Psynaps", exact=True)).to_be_in_viewport()
    assert case.bounding_box()["y"] >= page.locator("header").bounding_box()["height"]
    assert case.locator("dl").count() == 0, "Keep product usage qualitative"
    usage = "psicólogos de Argentina usan Psynaps" if es else "psychologists in Argentina use Psynaps"
    assert usage.lower() in case.inner_text().lower()
    link = case.get_by_role("link", name="Conocer Psynaps" if es else "Visit Psynaps")
    expect(link).to_be_visible()
    expect(link).to_have_attribute("href", "https://psynaps.app/")
    topics = (["Producto", "Calidad", "Operación", "IA responsable"] if es
              else ["Product", "Quality", "Operations", "Responsible AI"])
    expect(case.locator("summary")).to_have_text(topics)
    for detail in case.locator("details").all():
        if detail.get_attribute("open") is None:
            detail.locator("summary").press("Enter")
        expect(detail.locator("p")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        detail.locator("summary").press("Space")
        expect(detail.locator("p")).to_be_hidden()


def check_budget(page, language):
    es = language == "es"
    page.locator('#psynaps a[href="#budget"]').press("Enter")
    budget = page.locator("#psynaps + #budget")
    title = "Presupuesto del hogar" if es else "Household Budget"
    expect(budget.get_by_role("heading", name=title)).to_be_in_viewport()
    expect(budget).to_contain_text("Datos ficticios" if es else "Sample data")
    options = budget.get_by_role("radio")
    expect(options).to_have_count(2)
    result = budget.locator('[role="status"] > div:visible')
    for index, key in [(0, None), (1, "ArrowRight"), (0, "ArrowLeft")]:
        if key:
            options.nth(1 - index).press(key)
        expect(options.nth(index)).to_be_checked()
        expect(result).to_have_count(1)
        expect(result).to_have_attribute("id", options.nth(index).get_attribute("aria-controls"))
        amounts = ["3.34", "3.34", "3.33", "10.01"] if not index else ["3.34"] * 3 + ["10.02"]
        if es:
            amounts = [amount.replace(".", ",") for amount in amounts]
        expect(result.locator("dd")).to_have_text(amounts)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_method(page, language):
    es = language == "es"
    assert ("cientos de pruebas" if es else "hundreds of tests") in page.locator(".hero-lede").inner_text()
    projects = page.locator(".projects details")
    assert projects.count() == 2
    for project in projects.all():
        project.locator("summary").press("Enter")
        expect(project.locator("p").first).to_be_visible()
        assert ("simulado" if es else "simulated") in project.inner_text().lower()
        project.locator("summary").press("Enter")
    page.locator('.workflows a[href="#process"]').click()
    walk = page.locator("#process")
    expect(walk.get_by_role("heading", name="How I Engineer Quality")).to_be_in_viewport()
    steps = walk.get_by_role("radio")
    labels = (["Requisito", "Negocio", "Riesgos", "Estrategia", "Agentes", "Validación", "Evidencia"]
              if es else ["Requirement", "Business", "Risks", "Strategy", "Agents", "Validation", "Evidence"])
    assert steps.count() == len(labels)
    steps.first.focus()
    for index, label in enumerate(labels):
        if index:
            page.keyboard.press("ArrowRight")
        selected = steps.nth(index)
        expect(selected).to_be_checked()
        expect(selected).to_have_accessible_name(label)
        panel = walk.locator('[role="status"] > div:visible')
        expect(panel).to_have_count(1)
        expect(panel).to_have_attribute("id", selected.get_attribute("aria-controls"))
        expect(panel).to_contain_text(label)
        expect(panel.locator("dd")).to_have_count(2)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_notes(page, language):
    anchor = "#notas" if language == "es" else "#notes"
    page.locator(f'nav a[href="{anchor}"]').click()
    notes = page.locator(anchor)
    expect(notes.get_by_role("heading", name="Field Notes")).to_be_in_viewport()
    entries = notes.locator("details")
    assert entries.count() == 5
    assert entries.locator("summary").filter(has_text="Lighthouse").count() == 1
    for entry in entries.all():
        closed_height = entry.bounding_box()["height"]
        entry.locator("summary").press("Enter")
        assert entry.locator("p:visible").count() >= 2
        assert entry.evaluate(
            """note => {
                const last = note.querySelector("p:last-child");
                const divider = note.getBoundingClientRect().bottom
                    - parseFloat(getComputedStyle(note).borderBottomWidth);
                const gap = divider - last.getBoundingClientRect().bottom;
                return gap >= parseFloat(getComputedStyle(last).lineHeight);
            }"""
        ), "Leave one line of space before the divider"
        if "Lighthouse" in entry.locator("summary").inner_text():
            assert "Tab" in entry.inner_text()
            assert "profundizar" not in entry.inner_text() and "deepen" not in entry.inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        entry.locator("summary").press("Space")
        expect(entry.locator("p").first).to_be_hidden()
        assert entry.bounding_box()["height"] == closed_height


def check_lab(page, language):
    es = language == "es"
    lab = page.locator("#lab")
    page.locator('nav a[href="#lab"]').click()
    assert page.url.endswith("#lab")
    expect(lab.get_by_role("heading", name="Quality Engineering Lab")).to_be_in_viewport()
    assert lab.bounding_box()["y"] >= page.locator("header").bounding_box()["height"]
    cases = lab.locator("article")
    picker = lab.locator(".case-picker").get_by_role("radio")
    assert cases.count() == picker.count() == 3

    def select_case(index):
        if index:
            picker.nth(index - 1).press("ArrowRight")
        expect(picker.nth(index)).to_be_checked()
        assert lab.locator("article:visible").count() == 1
        case = cases.nth(index)
        assert case.is_visible()
        assert ("Caso simulado" if es else "Simulated case") in case.inner_text()
        assert page.locator("html").evaluate("el => el.scrollWidth <= el.clientWidth")
        summary = case.locator("summary")
        summary.press("Enter")
        expect(case.locator("details p")).to_be_visible()
        return case

    def check_result(case, choice, expected):
        radio = case.get_by_role("radio", name=choice, exact=True)
        radio.click()
        expect(radio).to_be_checked()
        result = case.locator(".demo").get_by_role("status")
        visible_result = result.locator(":scope > div:visible")
        expect(visible_result).to_have_count(1)
        expect(visible_result).to_contain_text(expected)

    trip = select_case(0)
    assert ("heurística" if es else "heuristic") in trip.inner_text().lower()
    assert "mutation testing" in trip.inner_text().lower()
    expect(trip.get_by_role("radio", name="24 h")).to_be_checked()
    check_result(trip, "23 h", "Ambas cobran" if es else "Both charge")
    check_result(trip, "24 h", "La prueba detecta" if es else "The test catches")
    check_result(trip, "25 h", "Ambas permiten" if es else "Both allow")

    time = trip.locator(".reschedule")
    choices = time.get_by_role("radio")
    expect(choices.first).to_be_checked()
    result = time.locator('[role="status"] > div:visible')
    expect(result).to_have_count(1)
    expect(result).to_contain_text("22 h")
    expect(result).to_contain_text("Con cargo" if es else "Fee")
    choices.first.press("ArrowRight")
    expect(choices.last).to_be_checked()
    expect(result).to_have_count(1)
    expect(result).to_contain_text("26 h")
    expect(result).to_contain_text("Gratis" if es else "Free")
    expect(trip.get_by_role("radio", name="25 h")).to_be_checked()

    payment = select_case(1)
    check_result(payment, "Solo pedido" if es else "Order only", "1/1")
    check_result(payment, "Pedido y cobros" if es else "Order and charges", "1/2")

    agents = select_case(2)
    for name in ("Portable Work Method", "Portable QA Harness"):
        assert name in agents.inner_text()
    stages = ("Diseño", "Revisión", "Evidencia") if es else ("Design", "Review", "Evidence")
    for stage, step in zip(stages, ("01", "03", "05")):
        check_result(agents, stage, step)
    picker.first.click()
    expect(trip.get_by_role("radio", name="25 h")).to_be_checked()


def check_typography(page):
    stylesheet = page.locator('link[rel="stylesheet"][href^="https://fonts.googleapis.com/"]')
    families = parse_qs(urlsplit(stylesheet.get_attribute("href")).query)["family"]
    assert {family.split(":")[0] for family in families} == {"DM Sans", "Fraunces"}, families
    for selector, family in (("h1, h2", "Fraunces"), (".hero-lede, .role, .nav-links a", "DM Sans")):
        fonts = page.locator(selector).evaluate_all(
            "els => els.map(el => getComputedStyle(el).fontFamily.split(',')[0])"
        )
        assert fonts and all(font.strip('"') == family for font in fonts), fonts
    assert page.locator(".nav-links a").evaluate_all(
        """links => links.every(link => {
            const style = getComputedStyle(link);
            const text = document.createRange();
            text.selectNodeContents(link);
            return parseFloat(style.fontSize) >= 13 && text.getClientRects().length === 1;
        })"""
    ), "Each navigation label needs to fit on one line at 13px or larger"


def check_home_emblem(page, path, language):
    label = "Kevin Tea, inicio" if language == "es" else "Kevin Tea, home"
    home = page.get_by_role("link", name=label, exact=True)
    assert home.get_attribute("href") == path
    assert home.locator('svg[aria-hidden="true"]').is_visible(), "Missing coastal emblem"
    assert not home.inner_text().strip(), "The emblem replaces the initials"


def check_portrait(page):
    photo = page.locator(".portrait")
    assert photo.evaluate("el => getComputedStyle(el).objectPosition") == "0% 50%"
    assert photo.evaluate("el => getComputedStyle(el).boxShadow") == "none"
    assert page.locator(".portrait-wrap").evaluate(
        """el => ['::before', '::after'].every(pseudo =>
            !getComputedStyle(el, pseudo).backgroundImage.includes('tide.svg'))"""
    ), "The portrait should not have a separate decorative arch"


def check_page(page, path, width):
    language, peer, work, method, contact = PAGES[path]
    page.set_viewport_size({"width": width, "height": 850})
    page.goto(ORIGIN + path)
    assert page.locator("html").get_attribute("lang") == language
    check_home_emblem(page, path, language)
    check_portrait(page)
    icon = page.locator('link[rel="icon"]').get_attribute("href")
    assert icon.startswith("/assets/favicon.png?"), "Use a fresh URL for the coastal icon"
    assert page.evaluate(
        """async href => {
            const image = new Image();
            image.src = href;
            await image.decode();
            return image.naturalWidth === image.naturalHeight && image.naturalWidth >= 32;
        }""",
        icon,
    )
    assert page.locator("h1").inner_text().strip() == "Kevin Tea"
    assert page.locator(".role").inner_text().strip() == "Quality Engineer"
    check_typography(page)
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
    title = "Orquestación de agentes" if language == "es" else "Agent orchestration"
    agents = page.locator(".disciplines details").filter(has_text=title)
    agent_text = agents.text_content()
    criteria = "criterios de aceptación" if language == "es" else "acceptance criteria"
    assert criteria in agent_text
    workflow_text = workflows.inner_text()
    for tool in ("Codex", "Gentle AI", "Engram", "Claude Code", "OpenCode"):
        assert tool not in workflow_text, tool
        assert tool not in agent_text, tool

    check_psynaps(page, language)
    check_budget(page, language)
    check_method(page, language)
    check_lab(page, language)
    check_notes(page, language)
    assert not page.locator("body").evaluate(r"el => el.innerText.includes('\\n')")
    a11y = "#accesibilidad" if language == "es" else "#accessibility"
    page.locator(f'main a[href="{a11y}"]').click()
    expect(page.locator(f"{a11y} h2")).to_be_in_viewport()
    accessibility = page.locator(a11y).inner_text()
    assert "a11y" in accessibility.lower()
    keyboard = "teclado" if language == "es" else "keyboard"
    for practice in ("axe", "Lighthouse", keyboard):
        assert practice in accessibility, practice
    if language == "es":
        checks = ("Aplico las pautas WCAG", "mensaje de error", "foco")
    else:
        checks = ("I apply WCAG", "error message", "focus")
    for check in checks:
        assert check in accessibility, check
    assert "profundizar" not in accessibility and "deepen" not in accessibility
    hobby = "trekking" if language == "es" else "hike"
    assert hobby in page.locator(".about").inner_text()
    assert not page.locator('a[href^="mailto:"], a[href^="tel:"]').count()
    for section in page.locator("details:visible").all():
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
