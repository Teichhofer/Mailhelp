"""7.9.7: the landing page sources in landing/ reproduce the delivered site byte for byte."""
import runpy
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "landing"
BUILD = ROOT / "build_site.py"


def files(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*")) if path.is_file() and "__pycache__" not in path.parts}


def build(copy: Path, monkeypatch) -> None:
    monkeypatch.setenv("INBOXSTRIDE_SITE_ROOT", str(copy))
    runpy.run_path(str(BUILD), run_name="build_site")


def test_a_fresh_build_regenerates_every_delivered_page_identically(tmp_path, monkeypatch, capsys):
    copy = tmp_path / "landing"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
    generated = [path for path in (copy / "public").rglob("*") if path.suffix in {".html", ".xml", ".txt"}
                 and path.name != "DM-Sans-OFL.txt"]
    for path in generated:
        path.unlink()  # pages, sitemap and robots.txt come from the sources only
    build(copy, monkeypatch)
    assert files(copy) == files(ROOT)
    assert capsys.readouterr().out.splitlines() == [
        "Static pages generated", "Fingerprinted local assets and formatted static pages"]


def test_the_build_writes_only_into_its_root(tmp_path, monkeypatch, capsys):
    before = files(ROOT)
    copy = tmp_path / "landing"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
    (copy / "content" / "terms-de.html").write_text("<h1>Geänderte Bedingungen</h1>", encoding="utf-8")
    build(copy, monkeypatch)
    capsys.readouterr()
    assert "Geänderte Bedingungen" in (copy / "public" / "nutzungsbedingungen" / "index.html").read_text("utf-8")
    assert files(ROOT) == before


def test_the_trial_form_shows_exactly_the_statements_the_form_service_stores():
    """9.1.34: the stored consent text is the text the visitor saw (links removed), in both languages."""
    import re

    import lead_service

    for language, page in [("de", "index.html"), ("en", "en/index.html")]:
        html = re.sub(r">\s+<", "><", (ROOT / "public" / page).read_text("utf-8"))  # the build breaks lines
        labels = [re.sub(r"<[^>]+>", "", label) for label in re.findall(
            r'<label class="consent"><input type="checkbox" name="(?:consent|transfer)" value="yes" required>'
            r"<span>(.*?)</span></label>", html)]
        shown = [re.sub(r" \((?:Risiken und Hinweise|risks and details)\)", "", label) for label in labels]
        assert shown == [lead_service.CONSENT[language], lead_service.TRANSFER[language]]
        assert "24" in html and ("Testaccount" in html or "trial account" in html)


def test_every_page_links_the_trial_agreement():
    for path in sorted((ROOT / "public").rglob("index.html")):
        html = path.read_text("utf-8")
        assert 'href="/testvereinbarung/"' in html or 'href="/en/trial-agreement/"' in html, path
    assert "/testvereinbarung/" in (ROOT / "public" / "sitemap.xml").read_text("utf-8")


def test_demo_screenshots_declare_their_real_size_and_navigation_targets_exist():
    """9.2 (AP2/AP3): fixed image dimensions match the PNG; every menu entry and CTA position is present."""
    import re
    import struct

    for page, language in [("index.html", "de"), ("en/index.html", "en")]:
        html = (ROOT / "public" / page).read_text("utf-8")
        tag = re.search(rf'<img class="hero-image" src="/assets/(demo-{language}\.[0-9a-f]{{12}}\.png)" '
                        r'width="(\d+)" height="(\d+)"', html)
        assert tag, page
        width, height = struct.unpack(">II", (ROOT / "public/assets" / tag.group(1)).read_bytes()[16:24])
        assert (int(tag.group(2)), int(tag.group(3))) == (width, height)
        nav = re.search(r'<nav class="nav".*?</nav>', html, re.S).group(0)
        targets = re.findall(r'href="/(?:en/)?#([a-z-]+)"', nav)
        assert len(targets) == 4 and all(f'id="{target}"' in html for target in targets)
        assert sorted(re.findall(r'data-cta-position="(\w+)"', html)) == ["example", "footer", "header", "hero"]
        assert html.count("<details>") == 6


def test_privacy_pages_describe_the_9_2_measurement_instead_of_the_old_demo_statement():
    for page, present, absent in [
            ("datenschutz/index.html", ["Statistik in der Demo", "inboxstride_demo_consent", "Position"],
             "In der Demo wird kein Google Analytics eingebunden"),
            ("en/privacy/index.html", ["Analytics in the demo", "inboxstride_demo_consent", "position"],
             "Google Analytics is not embedded in the demo")]:
        html = (ROOT / "public" / page).read_text("utf-8")
        assert all(text in html for text in present) and absent not in html, page
