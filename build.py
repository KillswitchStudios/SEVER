"""Builds the SEVER: Ink & Steel site.

Each file in updates/ is one update. It becomes its own page, notes/<file name>/,
laid out like a review page: one section per "## " heading, clips in grids, and the
post's text in a "::: post" block. Its clips and pictures live in media/<date>/ (the
first 10 characters of the file name). The home page lists every update as a card.
No packages needed:
    python build.py
writes index.html and notes/; open them to preview, then commit and push them.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def clip(line, media, root=""):
    parts = [p.strip() for p in line[2:].split("|")]
    src, title = parts[0], parts[1] if len(parts) > 1 else ""
    cap = parts[2] if len(parts) > 2 else ""
    path = f"{root}media/{media}/{src}"
    if src.lower().endswith((".mp4", ".webm")):
        el = (f'<video src="{path}" muted loop playsinline preload="none"></video>')
    else:
        el = f'<img src="{path}" alt="{html.escape(title)}" loading="lazy">'
    if not title:
        return f"<figure>{el}</figure>"
    return (f"<figure>{el}<figcaption><b>{inline(title)}</b>{inline(cap)}</figcaption></figure>")


def body(md, media, root=""):
    out, para, items = [], [], []
    lines = md.splitlines()
    i = 0

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            items.clear()

    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("::: post"):
            flush()
            inner = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                inner.append(lines[i])
                i += 1
            out.append('<div class="post">' + body("\n".join(inner), media, root) + "</div>")
        elif s.startswith(":::"):
            flush()
            label = s[3:].strip()
            small = label == "small"   # one clip at a small size, such as a close-up under a full window
            label = "" if small else label[len("clips"):].strip() if label.startswith("clips") else label
            figs = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                if lines[i].strip().startswith("- "):
                    figs.append(clip(lines[i].strip(), media, root))
                i += 1
            if label:
                out.append(f'<p class="sub">{inline(label)}</p>')
            cls = "grid one" if len(figs) == 1 else "grid"
            if len(figs) == 1 and "<figcaption>" not in figs[0] and not small:
                cls = "grid wide"
            out.append(f'<div class="{cls}">' + "".join(figs) + "</div>")
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            i -= 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            rest = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{rest}</tbody></table></div>')
        elif s.startswith("### "):
            flush(); out.append(f"<h4>{inline(s[4:])}</h4>")
        elif s.startswith("## "):
            flush(); out.append(f"<h3>{inline(s[3:])}</h3>")
        elif s.startswith("- "):
            if para:
                flush()
            items.append(s[2:])
        elif not s:
            flush()
        else:
            if items:
                flush()
            para.append(s)
        i += 1
    flush()
    return "\n".join(out)


def read_update(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["slug"] = path.stem
    meta["media"] = path.stem[:10]
    meta["body"] = m.group(2)
    return meta


def nice_date(d):
    y, mo, da = d.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{int(da)} {months[int(mo) - 1]} {y}"


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def render_card(u):
    head = ""
    pic = u.get("header") or u.get("card")
    if pic:
        head = f'<img src="media/{u["media"]}/{pic}" alt="" loading="lazy">'
    return f"""
<a class="card" href="notes/{u['slug']}/">{head}<div class="cin">
<span class="kind">{html.escape(u.get('kind', 'Update'))}</span><span class="date">{nice_date(u['date'])}</span>
<h2>{html.escape(u['title'])}</h2><p class="dek">{inline(u.get('dek', ''))}</p>
<span class="more">Read the notes</span></div></a>"""


def render_page(u, tpl):
    root = "../../"
    parts = re.split(r"^## (.+)$", u["body"], flags=re.M)
    sections, nav = [], []
    for title, text in zip(parts[1::2], parts[2::2]):
        sid = slugify(title)
        nav.append(f'<a href="#{sid}">{inline(title)}</a>')
        # a "> line" right under a heading is its tagline, shown above it
        tag, m = "", re.match(r"\s*> (.+)\n", text)
        if m:
            tag, text = f'<p class="tag">{inline(m.group(1))}</p>\n', text[m.end():]
        sections.append(f'{tag}<h2 id="{sid}">{inline(title)}</h2>\n{body(text, u["media"], root)}')
    # the link preview (Discord, X): the 16:9 card when there is one
    pic = u.get("card") or u.get("header")
    head = ""
    if u.get("header"):
        head = f'<header><img src="{root}media/{u["media"]}/{u["header"]}" alt="{html.escape(u["title"])}"></header>'
    page = tpl
    for k, v in SITE.items():
        page = page.replace("{{" + k + "}}", html.escape(v))
    fill = {"title": html.escape(u["title"]), "kind": html.escape(u.get("kind", "Update")),
            "date": nice_date(u["date"]), "dek": inline(u.get("dek", "")), "header": head,
            "nav": "".join(nav), "sections": "\n".join(sections), "slug": u["slug"],
            "share": f'{root}media/{u["media"]}/{pic}' if pic else f"{root}media/site/share.jpg",
            "share_abs": SITE["url"] + (f'media/{u["media"]}/{pic}' if pic else "media/site/share.jpg"),
            "close": f'<p>{inline(u["close"])}</p>' if u.get("close") else "",
            "dek_text": html.escape(u.get("dek", ""))}
    for k, v in fill.items():
        page = page.replace("{{" + k + "}}", v)
    return page


def main():
    updates = sorted((read_update(p) for p in (ROOT / "updates").glob("*.md")),
                     key=lambda u: u["slug"], reverse=True)
    tpl = (ROOT / "template.html").read_text(encoding="utf-8")
    notes = "\n".join(render_card(u) for u in updates)
    ptpl = (ROOT / "update.html").read_text(encoding="utf-8")
    if (ROOT / "notes").exists():
        shutil.rmtree(ROOT / "notes")
    for u in updates:
        d = ROOT / "notes" / u["slug"]
        d.mkdir(parents=True)
        (d / "index.html").write_text(render_page(u, ptpl), encoding="utf-8")
    page = tpl
    for k, v in SITE.items():
        page = page.replace("{{" + k + "}}", html.escape(v))
    page = page.replace("{{notes}}", notes)
    guide = (ROOT / "pages" / "how-to-play.md").read_text(encoding="utf-8")
    page = page.replace("{{howto}}", body(guide, "how-to-play"))
    # GitHub Pages serves this folder as it is (main, root): index.html beside media/
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    (ROOT / ".nojekyll").write_text("")
    print(f"built {len(updates)} update(s) into index.html")


if __name__ == "__main__":
    main()
