"""Builds the GitHub Pages site from the README files.

Edit the README files only. GitHub rebuilds the site on every push to main.
To preview: pip install markdown==3.11 && python3 site/build.py _site
"""
import html
import pathlib
import re
import shutil
import sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/anshug/career-and-life-resources"
BASE = "https://anshug.github.io/career-and-life-resources/"

PAGES = [
    {
        "src": "README.md", "out": "", "up": "",
        "title": "Career and Life Resources",
        "doc_title": "Career and Life Resources: Free Checklists and Guides",
        "lead": "Free checklists and guides for your career, money and everyday life.",
        "desc": "Free checklists and guides by Anshu Gupta for your career, money and everyday life: executive inbox cleanup, Amex Platinum credits, power outages and emergency preparation.",
        "buttons": [("#resources", "See the Resources")],
        "github": REPO, "image": None, "toc": False,
    },
    {
        "src": "executive-inbox-cleanup-runbook/README.md",
        "out": "executive-inbox-cleanup-runbook/", "up": "../",
        "title": "Executive Inbox Cleanup Runbook",
        "doc_title": "Executive Inbox Cleanup Runbook: Gmail Prompts, Filters and Script",
        "lead": "Clear an overloaded Gmail inbox with an AI assistant, and keep it clear.",
        "desc": "Free runbook to clean up an overloaded Gmail inbox with AI: ready-to-paste prompts, 11 Gmail filters, a two-day auto-archive script and rules for what never to delete.",
        "buttons": [("#quick-start", "Quick Start"), ("#filter-library", "Get the Filters")],
        "github": REPO + "/tree/main/executive-inbox-cleanup-runbook",
        "image": "link-preview.jpg", "toc": True, "keep": ("Cognitive", "**Last updated"),
    },
    {
        "src": "amex-platinum-checklist-2027/README.md",
        "out": "amex-platinum-checklist-2027/", "up": "../",
        "title": "Amex Platinum Month-by-Month Checklist (2027)",
        "doc_title": "Amex Platinum Checklist 2027: Credits and Deadlines by Month",
        "lead": "Use every Amex Platinum credit in 2027, month by month, before it expires.",
        "desc": "Free 2027 checklist for the U.S. Amex Platinum card: which credits to use each month, one-time enrollments, deadlines, what changed and a Google Sheets tracker.",
        "buttons": [("https://docs.google.com/spreadsheets/d/1GajRV3wSuhS1aZ3QsET5gjEvXOxXELPi_goytF0EiWk/edit?usp=sharing", "Open the Google Sheet"), ("https://docs.google.com/spreadsheets/d/1GajRV3wSuhS1aZ3QsET5gjEvXOxXELPi_goytF0EiWk/copy", "Make Your Own Copy")],
        "github": REPO + "/tree/main/amex-platinum-checklist-2027",
        "image": "link-preview-amex-platinum-checklist-2027.jpg", "toc": True, "keep": ("The American Express",), "checklist": True,
    },
    {
        "src": "power-outage-checklist/README.md",
        "out": "power-outage-checklist/", "up": "../",
        "title": "Power Outage Checklist",
        "doc_title": "Power Outage Checklist: What to Buy, Do and Check at Home",
        "lead": "What to buy, what to do before a storm, how to stay safe and what to check when the power returns.",
        "desc": "Free power outage checklist for your home: power, heat, food, water, medical needs, carbon monoxide safety, when to evacuate and what to check afterward.",
        "buttons": [("https://docs.google.com/spreadsheets/d/1VVQ7AWmwChUR44fdZo_cVlV3e0Qp_pg5D5-BcSPKHlE/edit?usp=sharing", "Open the Google Sheet"), ("https://docs.google.com/spreadsheets/d/1VVQ7AWmwChUR44fdZo_cVlV3e0Qp_pg5D5-BcSPKHlE/copy", "Make Your Own Copy")],
        "github": REPO + "/tree/main/power-outage-checklist",
        "image": "link-preview-power-outage-checklist.jpg", "toc": True, "keep": ("A long outage",), "checklist": True,
    },
]


def slugify(value, _sep="-"):
    """Same heading anchors as GitHub, so README links also work here."""
    return re.sub(r"[^\w\- ]", "", value.lower()).strip().replace(" ", "-")


def task(m):
    label = html.escape(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip())
    return f'<li class="task"><input type="checkbox" aria-label="{label}">{m.group(1)}'


def render(page):
    text = (ROOT / page["src"]).read_text(encoding="utf-8")
    start = text.find("\n## ")
    intro, body = text[:start], text[start:]
    if page["toc"]:
        # Keep only the opening paragraphs. The page header covers the rest.
        keep = [p for p in intro.split("\n\n") if p.startswith(page["keep"])]
        if page.get("checklist"):
            keep.append("Tick items off as you go. Your ticks are saved only in this browser.")
        body = "\n\n".join(keep) + "\n" + body
    body = re.sub(r"^  - ", "    - ", body, flags=re.M)  # nested lists need four spaces here
    if page.get("checklist"):
        body = re.sub(r"(?<![(<\[\"])(https?://[^\s)>]+)", r"<\1>", body)  # bare links
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        extension_configs={"toc": {"slugify": slugify}},
    )
    out = md.convert(body)
    folder = page["out"]

    def link(m):
        url = m.group(1)
        if re.match(r"(https?:|#|mailto:)", url):
            return m.group(0)
        if url == "../README.md":
            return 'href="../"'
        for other in PAGES[1:]:
            if url == other["src"] and not folder:
                return f'href="{other["out"]}"'
        return f'href="{REPO}/blob/main/{folder}{url}"'

    out = re.sub(r'href="([^"]+)"', link, out)
    out = re.sub(r"<p>(\s*<a [^>]*><img.*?)</p>", "", out, flags=re.S)  # repo badges
    out = out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    out = out.replace("<th>", '<th scope="col">')
    out = re.sub(r"<li>\[ \] (.*)", task, out)
    out = re.sub(r"(<pre>.*?</pre>)", r'<div class="code"><button type="button">Copy</button>\1</div>', out, flags=re.S)
    toc = "".join(
        f'<li><a href="#{t["id"]}">{t["name"]}</a></li>'
        for t in md.toc_tokens
        if t["name"] not in ("License", "Sources", "Changelog")
    )
    return out, toc


def build(page, dest):
    content, toc = render(page)
    url = BASE + page["out"]
    e = html.escape
    img = url + page["image"] if page["image"] else ""
    values = {
        "DOC_TITLE": e(page["doc_title"]), "TITLE": e(page["title"]), "LEAD": e(page["lead"]),
        "DESC": e(page["desc"]), "URL": url, "UP": page["up"], "GITHUB": page["github"], "REPO": REPO,
        "OG_IMAGE": f'<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="600"><meta property="og:image:alt" content="{e(page["title"])} by Anshu Gupta"><meta name="twitter:card" content="summary_large_image">' if img else "",
        "BUTTONS": "".join(f'<a class="btn{" p" if i == 0 else ""}" href="{h}">{e(t)}</a>' for i, (h, t) in enumerate(page["buttons"])),
        "HOME": '<a href="../">All Resources</a>' if page["up"] else "",
        "TOC": f'<nav class="toc" aria-label="On this page"><details open><summary>On This Page</summary><ul>{toc}</ul></details></nav>' if page["toc"] else "",
        "LAYOUT": "cols" if page["toc"] else "one",
        "CONTENT": content,
    }
    template = (ROOT / "site/template.html").read_text(encoding="utf-8")
    result = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)
    folder = dest / page["out"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(result, encoding="utf-8")
    if page["image"]:
        shutil.copy(ROOT / "site" / page["image"], folder / page["image"])


def main():
    dest = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
    dest.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        build(page, dest)
    shutil.copytree(ROOT / "site/assets", dest / "assets", dirs_exist_ok=True)
    urls = "".join(f"<url><loc>{BASE}{p['out']}</loc></url>" for p in PAGES)
    (dest / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    lines = "\n".join(f"- [{p['title']}]({BASE}{p['out']}): {p['desc']} Free under CC BY 4.0, by Anshu Gupta." for p in PAGES[1:])
    (dest / "llms.txt").write_text(f"# Career and Life Resources\n\n> {PAGES[0]['desc']}\n\nSource: {REPO}\n\n## Resources\n\n{lines}\n", encoding="utf-8")


main()
