"""Behaviour tests for the ORBIO site. Run from the repo root:  python -m unittest -v"""
import os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.request
from html.parser import HTMLParser

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"


def build(out, base_path=""):
    env = dict(os.environ, OUT_DIR=str(out), BASE_PATH=base_path)
    subprocess.run([sys.executable, str(SITE / "build.py")], cwd=SITE, env=env, check=True, capture_output=True)


class Page(HTMLParser):
    """The parts of a built page the tests look at."""
    def __init__(self, html):
        super().__init__()
        self.tags, self.ids, self._skip, self.text = [], set(), 0, []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if "id" in a:
            self.ids.add(a["id"])
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)

    def all(self, tag):
        return [a for t, a in self.tags if t == tag]


def pages(out):
    return {p.stem: Page(p.read_text(encoding="utf-8")) for p in sorted(out.glob("*.html"))}


class Built(unittest.TestCase):
    """Builds the site once per test class into a temporary folder."""
    base_path = ""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "out"
        build(cls.out, cls.base_path)
        cls.pages = pages(cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()


class BuiltPages(Built):
    def test_builds_into_the_requested_folder(self):
        self.assertTrue((self.out / "index.html").is_file())

    def test_internal_links_point_to_real_pages_and_anchors(self):
        broken = []
        for name, page in self.pages.items():
            for a in page.all("a"):
                href = a.get("href", "")
                if not href.startswith(("/", "#")):
                    continue
                path, _, frag = href.partition("#")
                target = "index" if path in ("", "/") else path.strip("/")
                if path and not (target in self.pages or (self.out / target).is_file()):
                    broken.append(f"{name}: {href}")
                elif frag and frag not in self.pages.get(target if path else name, Page("")).ids:
                    broken.append(f"{name}: {href} (no such anchor)")
        self.assertEqual(broken, [])

    def test_every_image_has_alt_and_its_real_size(self):
        # Known sizes of the exported images (independent of build.py).
        sizes = {f"orbio-0{i}.avif": ("1200", "670") for i in (1, 2, 3, 4, 6, 7)}
        sizes["orbio-05.avif"] = ("1376", "768")
        bad = []
        for name, page in self.pages.items():
            for img in page.all("img"):
                file = img.get("src", "").rsplit("/", 1)[-1]
                if "alt" not in img or (img.get("width"), img.get("height")) != sizes.get(file):
                    bad.append(f"{name}: {img}")
        self.assertEqual(bad, [])

    def test_every_page_has_title_one_h1_and_a_skip_link_to_main(self):
        for name, page in self.pages.items():
            with self.subTest(page=name):
                self.assertTrue("".join(page.text).strip())
                self.assertEqual(len(page.all("h1")), 1)
                self.assertTrue(any(a.get("href") == "#main" for a in page.all("a")))
                self.assertIn("main", page.ids)
                self.assertEqual(len(page.all("title")), 1)



class CopyRules(Built):
    """Text visitors read."""

    def test_copy_uses_typographic_apostrophes(self):
        straight = {n: re.findall(r"\w+'\w+", " ".join(p.text)) for n, p in self.pages.items()}
        self.assertEqual({n: w for n, w in straight.items() if w}, {})

    def test_copy_marks_the_brand_name_as_untranslatable(self):
        for name, page in self.pages.items():
            with self.subTest(page=name):
                brands = [a for t, a in page.tags if a.get("class") == "brand"]
                self.assertTrue(brands)
                self.assertTrue(all(a.get("translate") == "no" for a in brands))

    def test_copy_placeholders_are_listed(self):
        """Not a failure: prints the [placeholder] count so nothing ships unnoticed."""
        left = sum(len([a for a in p.all("span") if a.get("class") == "ph"]) for p in self.pages.values())
        print(f"\n  {left} [placeholder] items still to replace (see docs/content-todo.md)", file=sys.stderr)



class GitHubPagesBuild(Built):
    """The Pages mirror is served from /orbio_web/, so every root-relative URL needs that prefix."""
    base_path = "/orbio_web"

    def test_every_local_link_and_asset_carries_the_prefix(self):
        unprefixed = []
        for name, page in self.pages.items():
            for tag, attrs in page.tags:
                for key in ("href", "src"):
                    url = attrs.get(key) or ""
                    if url.startswith("/") and not url.startswith(("//", "/orbio_web/")) and url != "/orbio_web":
                        unprefixed.append(f"{name}: <{tag} {key}={url}>")
        self.assertEqual(unprefixed, [])



def get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


class PreviewServer(unittest.TestCase):
    """Runs site/dev.py against a copy of site/, so edits here never touch the real files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.site = pathlib.Path(self.tmp.name) / "site"
        shutil.copytree(SITE, self.site, ignore=shutil.ignore_patterns("out", "__pycache__"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}"
        self.proc = subprocess.Popen([sys.executable, str(self.site / "dev.py"), str(port), "--no-open"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.wait_for(lambda: get(self.url + "/")[0] == 200)

    def tearDown(self):
        self.proc.kill()
        self.proc.wait()
        self.tmp.cleanup()

    def wait_for(self, ok, seconds=10):
        end = time.time() + seconds
        while time.time() < end:
            try:
                if ok():
                    return
            except OSError:
                pass
            time.sleep(0.2)
        self.fail("timed out")

    def edit_build(self, old, new):
        f = self.site / "build.py"
        f.write_text(f.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")

    def test_serves_clean_urls_with_live_reload_and_404s(self):
        status, html = get(self.url + "/platform")
        self.assertEqual(status, 200)
        self.assertIn("/__reload", html)
        self.assertEqual(get(self.url + "/no-such-page")[0], 404)

    def test_saving_a_change_rebuilds_the_page(self):
        self.edit_build("Human biology, machine foresight.", "Human biology, mission foresight.")
        self.wait_for(lambda: "Human biology, mission foresight." in get(self.url + "/about")[1])

    def test_saving_the_home_page_rebuilds_it(self):
        f = self.site / "home.html"
        f.write_text(f.read_text(encoding="utf-8").replace("One cell.<br>Four layers.", "One cell.<br>Every layer.", 1), encoding="utf-8")
        self.wait_for(lambda: "One cell.<br>Every layer." in get(self.url + "/")[1])

    def test_a_broken_build_shows_the_error_and_recovers_when_fixed(self):
        self.edit_build("def build():", "def build(:")
        self.wait_for(lambda: get(self.url + "/")[0] == 500)
        self.assertIn("SyntaxError", get(self.url + "/about")[1])
        self.edit_build("def build(:", "def build():")
        self.wait_for(lambda: get(self.url + "/")[0] == 200)

    def test_assets_still_load_while_the_build_is_broken(self):
        self.edit_build("def build():", "def build(:")
        self.wait_for(lambda: get(self.url + "/")[0] == 500)
        status, css = get(self.url + "/assets/site.css")
        self.assertEqual(status, 200)
        self.assertIn(":root", css)


if __name__ == "__main__":
    unittest.main()
