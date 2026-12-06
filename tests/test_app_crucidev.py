"""Pagina scheda di CruciDev: app-crucidev.html."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = "app-crucidev.html"
APPLE = "https://apps.apple.com/it/app/crucidev/id6836021115"
PLAY = "https://play.google.com/store/apps/details?id=it.pikobit.crucidev"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def main_text():
    main = re.search(r"<main\b.*?</main>", read(PAGE), re.S).group(0)
    main = re.sub(r"<(script|style)\b.*?</\1>", " ", main, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", main))


def test_page_has_at_least_500_visible_words():
    assert len(main_text().split()) >= 500


def test_page_has_seo_basics_and_one_h1():
    html = read(PAGE)
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
    desc = re.search(r'<meta\s+name="description"\s+content="(.*?)"', html, re.S).group(1)
    assert len(title) <= 60 and title.endswith(" | Pikobit") and "CruciDev" in title
    assert 70 <= len(desc) <= 155
    assert len(re.findall(r"<h1\b", html)) == 1
    assert 'rel="canonical" href="https://pikobit.it/app-crucidev.html"' in html


def test_store_links_are_the_ones_already_on_the_site():
    html = read(PAGE)
    assert f'href="{APPLE}"' in html
    assert f'href="{PLAY}"' in html
    assert APPLE in read("lavori.html") and PLAY in read("lavori.html")


def test_has_four_faq_and_software_application_data():
    html = read(PAGE)
    assert len(re.findall(r"<details\b", html)) == 4
    assert '"@type": "SoftwareApplication"' in html
    assert "https://pikobit.it/app-crucidev.html#app" in html


def test_images_have_alt_and_size_and_exist():
    html = read(PAGE)
    for tag in re.findall(r"<img[^>]+>", html):
        assert 'alt="' in tag and "width=" in tag and "height=" in tag, tag
        src = re.search(r'src="([^"]+)"', tag).group(1)
        assert (ROOT / src).exists(), src


def test_does_not_name_ai_agents_before_release_1_2_0():
    low = read(PAGE).lower()
    for bad in ("agenti ai", "agente ai", "ai agent", "claude"):
        assert bad not in low, bad


def test_in_sitemap_and_linked_from_lavori():
    assert "<loc>https://pikobit.it/app-crucidev.html</loc>" in read("sitemap.xml")
    assert 'href="app-crucidev.html"' in read("lavori.html")
