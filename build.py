"""Builds the SEVER: Ink & Steel site into _site/.

Each file in updates/ is one patch note. Its clips and pictures live in
media/<date>/ (the first 10 characters of the file name). No packages needed:
    python build.py
then open _site/index.html.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def clip(line, media):
    parts = [p.strip() for p in line[2:].split("|")]
    src, title = parts[0], parts[1] if len(parts) > 1 else ""
    cap = parts[2] if len(parts) > 2 else ""
    path = f"media/{media}/{src}"
    if src.lower().endswith((".mp4", ".webm")):
        el = (f'<video src="{path}" muted loop playsinline preload="none"></video>')
    else:
        el = f'<img src="{path}" alt="{html.escape(title)}" loading="lazy">'
    return (f"<figure>{el}<figcaption><b>{inline(title)}</b>{inline(cap)}</figcaption></figure>")


def body(md, media):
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
        if s.startswith(":::"):
            flush()
            label = s[3:].strip()
            label = label[len("clips"):].strip() if label.startswith("clips") else label
            figs = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                if lines[i].strip().startswith("- "):
                    figs.append(clip(lines[i].strip(), media))
                i += 1
            if label:
                out.append(f'<p class="sub">{inline(label)}</p>')
            cls = "grid one" if len(figs) == 1 else "grid"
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


def render_update(u, first):
    head = ""
    if u.get("header"):
        head = f'<img class="uhead" src="media/{u["media"]}/{u["header"]}" alt="{html.escape(u["title"])}">'
    return f"""
<article class="update" id="{u['slug']}">
<details{' open' if first else ''}>
<summary><span class="kind">{html.escape(u.get('kind', 'Update'))}</span><span class="date">{nice_date(u['date'])}</span>
<h2>{html.escape(u['title'])}</h2><span class="more">Read the notes</span></summary>
{head}
<p class="dek">{inline(u.get('dek', ''))}</p>
{body(u['body'], u['media'])}
<p class="perma"><a href="#{u['slug']}">Link to this update</a></p>
</details>
</article>"""


def main():
    updates = sorted((read_update(p) for p in (ROOT / "updates").glob("*.md")),
                     key=lambda u: u["slug"], reverse=True)
    tpl = (ROOT / "template.html").read_text(encoding="utf-8")
    notes = "\n".join(render_update(u, i == 0) for i, u in enumerate(updates))
    page = tpl
    for k, v in SITE.items():
        page = page.replace("{{" + k + "}}", html.escape(v))
    page = page.replace("{{notes}}", notes)
    guide = (ROOT / "pages" / "how-to-play.md").read_text(encoding="utf-8")
    page = page.replace("{{howto}}", body(guide, "how-to-play"))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(page, encoding="utf-8")
    shutil.copytree(ROOT / "media", OUT / "media")
    (OUT / ".nojekyll").write_text("")
    print(f"built {len(updates)} update(s) into {OUT}")


if __name__ == "__main__":
    main()
