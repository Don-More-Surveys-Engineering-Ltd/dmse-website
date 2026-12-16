"""Build the DMSE website into public/.

    python build.py           build once
    python build.py --serve   build, then serve http://localhost:8040 (rebuilds on each page load)

Each file in content/ is one page. The file's path is its web address:
content/surveying.md -> /surveying/, content/careers/survey-crew-chief.md ->
/careers/survey-crew-chief/, content/index.md -> /.
The block between the --- lines at the top holds the page's settings (title,
description, image...); the rest is the page text in Markdown.
"""
from __future__ import annotations

import datetime as dt
import os
import shutil
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
CONTENT, TEMPLATES, STATIC, OUT = (ROOT / d for d in ("content", "templates", "static", "public"))


def read_page(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        _, front, body = text.split("---", 2)
        meta = yaml.safe_load(front) or {}
    rel = path.relative_to(CONTENT).with_suffix("")
    parts = [p for p in rel.parts if p != "index"]
    meta["url"] = "/" + "".join(p + "/" for p in parts)
    meta["out"] = OUT.joinpath(*parts, "index.html") if meta.get("url") != "/404/" else OUT / "404.html"
    meta["body"] = markdown.markdown(body, extensions=["attr_list", "md_in_html", "tables", "sane_lists"])
    meta.setdefault("layout", "page.html")
    return meta


def nav_items(site: dict) -> list[dict]:
    items = []
    for n in site["nav"]:
        if isinstance(n, dict):
            items.append({"title": n["title"], "children": [{"title": t, "url": u} for t, u in n["children"]]})
        else:
            items.append({"title": n[0], "url": n[1]})
    return items


def build() -> None:
    site = yaml.safe_load((ROOT / "site.yaml").read_text(encoding="utf-8"))
    site["nav_items"] = nav_items(site)
    site["year"] = dt.date.today().year
    # On Netlify, URL is the site's main address. Until www.dmse.ca is connected it's
    # dmse-website.netlify.app: keep that copy out of search results so it doesn't
    # compete with the real site.
    site["preview"] = os.environ.get("URL", "").endswith(".netlify.app")
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)

    pages = [read_page(p) for p in sorted(CONTENT.rglob("*.md"))]
    by_url = {p["url"]: p for p in pages}
    for page in pages:
        # Careers page lists the job pages under content/careers/ that aren't marked closed.
        if page["url"] == "/careers/":
            page["jobs"] = [p for p in pages if p["url"].startswith("/careers/") and p["url"] != "/careers/"
                            and not p.get("closed")]
        html = env.get_template(page["layout"]).render(page=page, site=site, pages=by_url)
        page["out"].parent.mkdir(parents=True, exist_ok=True)
        page["out"].write_text(html, encoding="utf-8")

    today = dt.date.today().isoformat()
    urls = [p for p in pages if not p.get("noindex") and not p.get("closed") and p["url"] != "/404/"]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{site['url']}{p['url']}</loc><lastmod>{today}</lastmod></url>\n" for p in urls)
        + "</urlset>\n", encoding="utf-8")
    robots = "User-agent: *\nDisallow: /\n" if site["preview"] else f"User-agent: *\nAllow: /\n\nSitemap: {site['url']}/sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"Built {len(pages)} pages into {OUT}")


def serve(port: int = 8040) -> None:
    import http.server
    import functools

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path.endswith("/") or self.path.endswith(".html"):
                build()
            super().do_GET()

    build()
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(OUT)))
    print(f"Serving http://localhost:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    serve() if "--serve" in sys.argv else build()
