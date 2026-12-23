import unittest
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from crodl.tools.version_check import NewVersion

TEMPLATES = Path(__file__).resolve().parent.parent / "crodl" / "server" / "templates"


class TestAPartNamePlaysThePart(unittest.TestCase):
    """
    Clicking a part's name starts that part.

    The name carries the same `data-play` attributes as the play icon, so the one
    handler in player.js serves both, and without JavaScript it stays plain text
    with the native player below it.
    """

    def test_the_name_carries_the_play_data(self):
        detail = (TEMPLATES / "detail.html").read_text(encoding="utf-8")

        self.assertIn('class="episode-title episode-title--play js-only"', detail)
        self.assertIn("data-play", detail)
        self.assertIn('<noscript><span class="episode-title">', detail)


def page_templates() -> list[Path]:
    """The templates that are pages, not the partials they include."""
    return sorted(
        path for path in TEMPLATES.glob("*.html") if not path.name.startswith("_")
    )


class TestTheEditSwitch(unittest.TestCase):
    """
    "Režim úprav" only where it means something: a work's own page.

    Every page draws the same menu now, and a switch that would change nothing
    there is just noise.
    """

    def test_the_menu_shows_it_only_where_a_page_allows_it(self):
        menu = (TEMPLATES / "_menu.html").read_text(encoding="utf-8")
        detail = (TEMPLATES / "detail.html").read_text(encoding="utf-8")

        self.assertIn("{% if edit_available is defined and edit_available %}", menu)
        self.assertIn("{% set edit_available = True %}", detail)


class TestTheHiddenDownloadForm(unittest.TestCase):
    """
    Only the download form folds away.

    The delete page uses `.add-form` for its own row; hiding every `.add-form`
    took that page's "Smazat" button off it, and nothing noticed for a while.
    """

    def test_the_css_hides_the_download_form_by_id(self):
        css = (TEMPLATES / "_style.html").read_text(encoding="utf-8")

        self.assertIn("html.js #download-form { display: none; }", css)
        self.assertNotIn("html.js .add-form { display: none; }", css)


class TestThePlayerIsIncludedOnce(unittest.TestCase):
    """
    The player bar belongs to the top bar, and to nothing else.

    Both used to include it, so the library page and the queue page carried two
    bars, two <audio> elements and two copies of player.js. Each copy wired the
    same buttons, so one click on pause called play() and then pause() - the
    reported "Pause nefunguje" - and pressing play in the bar did nothing.
    """

    def test_every_page_brings_the_player_exactly_once(self):
        """
        Either the page includes it, or the top bar it includes does - never both.

        Two copies of player.js wire the same buttons twice, which is what made a
        single click on pause call play() and then pause().
        """
        top = (TEMPLATES / "_top.html").read_text(encoding="utf-8")
        top_brings_it = '{% include "_player.html" %}' in top

        self.assertTrue(page_templates(), "the templates are not where they should be")

        for page in page_templates():
            text = page.read_text(encoding="utf-8")
            count = text.count('{% include "_player.html" %}')

            if top_brings_it and '{% include "_top.html" %}' in text:
                count += 1

            with self.subTest(page=page.name):
                self.assertEqual(
                    count, 1, f"{page.name} would carry the player {count} times"
                )


class TestTheUpdateNotice(unittest.TestCase):
    """The top bar says when PyPI has a newer cro-dl."""

    def setUp(self):
        self.env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True)

    def render(self, new_version=None) -> str:
        return self.env.get_template("_update.html").render(new_version=new_version)

    def test_a_newer_version_links_to_pypi(self):
        html = self.render(NewVersion(current="2.1.2", latest="2.2.0"))

        self.assertIn("Nová verze 2.2.0", html)
        self.assertIn("https://pypi.org/project/cro-dl/2.2.0/", html)
        self.assertIn("Nainstalováno 2.1.2", html)

    def test_nothing_is_shown_without_a_newer_version(self):
        self.assertEqual(self.render().strip(), "")

    def test_links_and_messages_sit_below_the_global_menu(self):
        # The header is the global menu; whatever a page adds - the way back, the
        # roots warning, the new-version notice - belongs under it, not above.
        header = (TEMPLATES / "_top.html").read_text(encoding="utf-8")
        menu = (TEMPLATES / "_menu.html").read_text(encoding="utf-8")
        closed = header.index("</header>")

        self.assertNotIn('{% include "_update.html" %}', menu)
        for fragment in (
            'class="back-link"',
            '{% include "_roots_warning.html" %}',
            '{% include "_update.html" %}',
        ):
            with self.subTest(fragment=fragment):
                self.assertGreater(header.index(fragment), closed)


if __name__ == "__main__":
    unittest.main()
