#!/usr/bin/env python3
"""Convert LinkedIn article exports (HTML) into Eleventy Markdown drafts.

Usage:
  python3 -I scripts/linkedin-to-md.py <export Articles dir> <repo root>

For each *published* article it writes src/posts/YYYY-MM-DD-<slug>.md with
`draft: true`, rewrites every image to a local path under
src/assets/images/posts/<slug>/, and writes .import/download-images.sh, a list
of curl commands that fetch the LinkedIn-hosted images to those paths.
The text is kept verbatim; only markup is converted.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BLOCK = {"p", "h1", "h2", "h3", "h4", "ul", "ol", "li", "figure", "blockquote", "pre", "hr", "div"}


def slugify(title):
    head = re.split(r"[:—–]| - ", title)[0]
    s = re.sub(r"[^a-z0-9]+", "-", head.lower()).strip("-")
    return s[:60].rstrip("-")


def md_escape(text):
    text = text.replace("\\", "\\\\").replace("*", "\\*").replace("`", "\\`")
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return text


class Converter(HTMLParser):
    """Turns the article content <div> into Markdown."""

    def __init__(self, slug):
        super().__init__(convert_charrefs=True)
        self.slug = slug
        self.out = []          # finished blocks
        self.buf = []          # inline buffer for current block
        self.stack = []        # open tags
        self.lists = []        # list types for nesting
        self.images = []       # (url, local_path)
        self.fig = None        # current figure: {"src":..., "cap":[]}
        self.pre = None
        self.link = None
        self.emph = []         # buffer indexes of open emphasis markers

    # ---- helpers
    @staticmethod
    def fix_flanking(text):
        """Use HTML tags where CommonMark would not parse ** / * emphasis.

        `**Overhead-**Indexes`: a closing delimiter after punctuation and
        directly before a word character is not right-flanking, so the
        asterisks would render literally. Same for openers after a word.
        """
        def repl(m):
            before, marker, inner, after = m.group(1), m.group(2), m.group(3), m.group(4)
            bad_close = after and after[0].isalnum() and not inner[-1].isalnum()
            bad_open = before and before[-1].isalnum() and not inner[0].isalnum()
            if bad_close or bad_open:
                tag = "strong" if marker == "**" else "em"
                return f"{before}<{tag}>{inner}</{tag}>{after}"
            return m.group(0)
        text = re.sub(r"(^|.)(\*\*)(?!\s)(.+?)(?<!\s)\*\*(.|$)", repl, text)
        return text

    def close_emphasis(self, marker):
        """Wrap the text since the matching open tag in `marker`.

        Whitespace is moved outside the markers (CommonMark won't treat
        `** text **` as emphasis), and empty/whitespace-only emphasis, which
        LinkedIn produces around &nbsp;, is dropped.
        """
        start = self.emph.pop()
        inner = "".join(self.buf[start + 1:])
        del self.buf[start:]
        core = inner.strip(" \xa0\t\n")
        if not core:
            self.buf.append(inner.replace("\xa0", " ") and " " if inner else "")
            return
        lead = " " if inner[:1] in (" ", "\xa0") else ""
        trail = " " if inner[-1:] in (" ", "\xa0") else ""
        self.buf.append(f"{lead}{marker}{core}{marker}{trail}")

    def flush(self, prefix=""):
        text = "".join(self.buf)
        self.buf = []
        text = text.replace("\xa0", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = text.strip()
        if not text:
            return
        text = self.fix_flanking(text)
        if not prefix:
            # Escape characters that would start a Markdown block.
            text = re.sub(r"^(#{1,6}\s|[-+]\s|>)", r"\\\1", text)
            text = re.sub(r"^(\d+)([.)])(\s)", r"\1\\\2\3", text)
        self.out.append(prefix + text)

    def add_image(self, src, caption=""):
        n = len(self.images) + 1
        local = f"/assets/images/posts/{self.slug}/{n:02d}.jpg"
        self.images.append((src, local))
        cap = caption.strip()
        alt = html.escape(cap or f"Figure {n}", quote=True)
        figure = f'<figure>\n  <img src="{local}" alt="{alt}" loading="lazy">'
        if cap:
            figure += f"\n  <figcaption>{html.escape(cap)}</figcaption>"
        figure += "\n</figure>"
        self.out.append(figure)

    # ---- parser hooks
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.pre is not None:
            if tag == "br":
                self.pre.append("\n")
            return
        if tag == "pre":
            self.flush()
            self.pre = []
            return
        if tag == "figure":
            self.flush()
            self.fig = {"src": None, "cap": []}
            return
        if tag == "img":
            src = a.get("src")
            if not src:
                return
            if self.fig is not None:
                self.fig["src"] = src
            else:
                self.flush()
                self.add_image(src)
            return
        if tag == "figcaption":
            self.stack.append(tag)
            return
        if tag in ("ul", "ol"):
            self.flush()
            self.lists.append(tag)
            return
        if tag == "li":
            self.flush()
            self.stack.append("li")
            return
        if tag == "hr":
            self.flush()
            self.out.append("---")
            return
        if tag == "br":
            self.buf.append("  \n")
            return
        if tag in ("strong", "b", "em", "i"):
            self.emph.append(len(self.buf))
            self.buf.append("")  # placeholder for the opening marker
        elif tag == "a":
            self.link = a.get("href", "")
            self.buf.append("[")
        elif tag in ("p", "h1", "h2", "h3", "h4", "blockquote"):
            self.flush()
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.pre is not None:
            if tag == "pre":
                code = "".join(self.pre).strip("\n")
                self.out.append("```text\n" + code + "\n```")
                self.pre = None
            return
        if tag == "figure":
            if self.fig and self.fig["src"]:
                self.add_image(self.fig["src"], "".join(self.fig["cap"]))
            self.fig = None
            return
        if tag in ("ul", "ol"):
            self.flush()
            if self.lists:
                self.lists.pop()
            return
        if tag in ("strong", "b", "em", "i") and self.emph:
            self.close_emphasis("**" if tag in ("strong", "b") else "*")
        elif tag == "a":
            self.buf.append(f"]({self.link})" if self.link else "]")
            self.link = None
        # close the matching tag on the stack
        if tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                if t == tag:
                    break
        if tag == "li":
            depth = max(len(self.lists) - 1, 0)
            marker = "1. " if self.lists and self.lists[-1] == "ol" else "- "
            self.flush("  " * depth + marker)
        elif tag in ("h1", "h2"):
            self.flush("## ")
        elif tag == "h3":
            self.flush("### ")
        elif tag == "h4":
            self.flush("#### ")
        elif tag == "blockquote":
            self.flush("> ")
        elif tag == "p" and "li" not in self.stack and "blockquote" not in self.stack:
            self.flush()

    def handle_data(self, data):
        if self.pre is not None:
            self.pre.append(data)
            return
        if "figcaption" in self.stack and self.fig is not None:
            self.fig["cap"].append(data)
            return
        self.buf.append(md_escape(data))

    def markdown(self):
        self.flush()
        is_item = lambda b: re.match(r"^(?: {2})*(?:- |1\. )", b) is not None
        parts = []
        for i, block in enumerate(self.out):
            if i:
                # Keep consecutive list items in one list; everything else
                # (notably HTML <figure> blocks) needs a blank line after it.
                parts.append("\n" if is_item(block) and is_item(self.out[i - 1]) else "\n\n")
            parts.append(block)
        return "".join(parts).strip() + "\n"


def parse_article(path):
    s = path.read_text(encoding="utf-8")
    title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).strip()
    published = re.search(r'class="published">Published on ([^<]+)<', s).group(1).strip()
    if not re.match(r"\d{4}-\d{2}-\d{2}", published):
        return None  # unpublished draft
    url_m = re.search(r'<h1><a href="([^"]+)"', s)
    series = re.search(r'class="series-title">([^<]+)<', s)
    body = s[s.index("<body"):]
    head, _, rest = body.partition("<h1>")
    cover = None
    for m in re.finditer(r'<img (?![^>]*series-logo)[^>]*src="([^"]+)"', head):
        cover = html.unescape(m.group(1))
    content = rest[rest.index('class="published"'):]
    content = content[content.index("<div>"):content.rindex("</div>") + 6]
    return {
        "title": title,
        "date": published[:10],
        "url": url_m.group(1) if url_m else None,
        "series": html.unescape(series.group(1)).strip() if series else None,
        "cover": cover,
        "content": content,
    }


def summary_from(md, limit=220):
    for block in md.split("\n\n"):
        b = block.strip()
        if not b or b.startswith(("#", "<", "-", "1.", ">", "```", "---")):
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", b)
        text = re.sub(r"\\([*`\\#>-])", r"\1", text).replace("**", "").replace("*", "")
        text = html.unescape(text)
        if len(text) < 60:
            continue
        if len(text) <= limit:
            return text
        cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:")
        return cut + "…"
    return ""


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def main(src_dir, repo):
    src_dir, repo = Path(src_dir), Path(repo)
    posts_dir = repo / "src" / "posts"
    downloads = []
    written = []
    for path in sorted(src_dir.glob("*.html")):
        art = parse_article(path)
        if not art:
            print(f"skip (unpublished draft): {path.name}")
            continue
        slug = slugify(art["title"])
        conv = Converter(slug)
        conv.feed(art["content"])
        body = conv.markdown()
        cover_local = None
        if art["cover"]:
            cover_local = f"/assets/images/posts/{slug}/cover.jpg"
            downloads.append((art["cover"], cover_local))
        downloads.extend(conv.images)
        fm = [
            "---",
            f"title: {yaml_str(art['title'])}",
            f"date: {art['date']}",
            f"summary: {yaml_str(summary_from(body))}",
            "draft: true",
            "templateEngineOverride: md",
        ]
        if art["series"]:
            fm.append(f"series: {yaml_str(art['series'])}")
        if art["url"]:
            fm.append(f"originalUrl: {yaml_str(art['url'])}")
        if cover_local:
            fm.append(f"cover: {yaml_str(cover_local)}")
        fm.append("---")
        out = posts_dir / f"{art['date']}-{slug}.md"
        out.write_text("\n".join(fm) + "\n\n" + body, encoding="utf-8")
        written.append((out.name, len(conv.images), len(body.split())))

    imp = repo / ".import"
    imp.mkdir(exist_ok=True)
    lines = [
        "#!/usr/bin/env bash",
        "# Downloads LinkedIn-hosted article images into the blog (links expire 2027-01-07).",
        "set -u",
        f'cd "{repo}"',
        "ok=0; fail=0",
    ]
    for url, local in downloads:
        dest = "src" + local
        lines.append(f'mkdir -p "$(dirname "{dest}")"')
        lines.append(
            f'if curl -fsSL --retry 2 -o "{dest}" {json.dumps(url)}; then ok=$((ok+1)); '
            f'else fail=$((fail+1)); echo "FAILED: {dest}"; rm -f "{dest}"; fi'
        )
    lines.append('echo "downloaded: $ok, failed: $fail"')
    (imp / "download-images.sh").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for name, n_img, words in written:
        print(f"{name:75} images={n_img:2d} words={words}")
    print(f"images to download: {len(downloads)} -> .import/download-images.sh")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
