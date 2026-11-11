#!/usr/bin/env python3
"""Build public GitHub Pages HTML and a searchable A4 PDF from resume.md."""
from __future__ import annotations

import html
import re
from pathlib import Path

from markdown_it import MarkdownIt
from weasyprint import HTML
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
source = (ROOT / "resume.md").read_text(encoding="utf-8")
lines = source.splitlines()
name = lines[0].removeprefix("# ").strip()
position = lines[1].replace("**", "").strip()
meta = lines[2].strip()
contact = lines[3].strip()
body = "\n".join(lines[4:])

md = MarkdownIt("commonmark", {"html": True, "typographer": True})

intro, experience = body.split("## Опыт", maxsplit=1)
# Keep each work-entry heading and its period together without making ATS extraction confusing.
experience = re.sub(
    r"(?m)^### (.+?)[ \t]*\|[ \t]*(.+?)[ \t]*$",
    lambda m: (
        f'<h3 class="job-title"><span class="job-name">{html.escape(m.group(1).strip())}'
        f'</span><span class="job-dates">{html.escape(m.group(2).strip())}</span></h3>'
    ),
    experience,
)
# A deliberate page break keeps the two most relevant AI cases together on page 1.
experience = experience.replace(
    '<h3 class="job-title"><span class="job-name">Монополия',
    '<div class="print-page-break"></div>\n<h3 class="job-title"><span class="job-name">Монополия',
    1,
)

HTML_DOCUMENT = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Олег Баташов — Senior AI Engineer, Applied AI & Agentic Systems">
  <title>Олег Баташов — Senior AI Engineer</title>
  <style>
    :root {{ --ink:#192737; --muted:#516176; --blue:#1c6989; --line:#ccdae1; --paper:#fff; }}
    * {{ box-sizing:border-box; }}
    html {{ background:#edf1f3; }}
    body {{ font-family:'Noto Sans', Arial, sans-serif; color:var(--ink); font-size:9.2pt; line-height:1.42; margin:0; }}
    a {{ color:#176889; text-decoration:none; }}
    .site-actions {{ max-width:210mm; margin:22px auto 0; padding:0 5px; text-align:right; font-size:13px; }}
    .site-actions a {{ display:inline-block; color:#fff; background:#1c6989; border-radius:7px; padding:9px 14px; font-weight:600; }}
    .resume {{ background:var(--paper); max-width:210mm; margin:12px auto 30px; padding:15mm 16mm 16mm; box-shadow:0 12px 40px #15243518; }}
    .hero {{ border-bottom:1.25px solid var(--line); margin:0 0 13px; padding:0 0 11px; }}
    .hero h1 {{ font-size:24pt; font-weight:750; letter-spacing:-.06em; margin:0 0 3px; line-height:1.08; color:#132334; }}
    .position {{ font-size:11.8pt; font-weight:650; color:var(--blue); margin:0 0 5px; letter-spacing:-.025em; }}
    .meta, .contacts {{ margin:0; color:var(--muted); font-size:8.25pt; line-height:1.65; }}
    .contacts a {{ font-weight:600; }}
    .intro {{ color:#25364a; margin-bottom:10px; }}
    .intro p {{ margin:0 0 7px; }}
    h2 {{ font-size:9.15pt; font-weight:750; letter-spacing:.09em; text-transform:uppercase; color:var(--blue); padding:0 0 3px; border-bottom:1px solid var(--line); margin:13px 0 8px; page-break-after:avoid; }}
    h3.job-title {{ display:flex; flex-wrap:wrap; align-items:baseline; justify-content:space-between; gap:4px 10px; margin:12px 0 5px; break-after:avoid; page-break-after:avoid; line-height:1.24; }}
    .job-name {{ font-weight:750; font-size:10pt; color:#1a2b3d; }}
    .job-dates {{ font-size:8pt; color:var(--muted); font-weight:500; white-space:nowrap; }}
    p {{ margin:0 0 6px; }}
    ul {{ margin:5px 0 8px; padding-left:17px; }}
    li {{ margin:0 0 4px; padding-left:1px; }}
    li::marker {{ color:var(--blue); font-size:.85em; }}
    strong {{ font-weight:700; }}
    code {{ font-family:inherit; font-weight:650; color:#1a5673; }}
    .print-page-break {{ display:none; }}
    @page {{ size:A4; margin:14mm 16mm 13mm; @bottom-right {{ content:counter(page) " / " counter(pages); font-family:'Noto Sans',Arial,sans-serif; font-size:7.5pt; color:#80909d; }} }}
    @media print {{
      :root {{ --ink:#192737; }}
      html {{ background:#fff; }}
      body {{ background:#fff; font-size:9.35pt; line-height:1.38; }}
      .site-actions {{ display:none; }}
      .resume {{ padding:0; margin:0; max-width:none; box-shadow:none; }}
      .hero {{ margin-bottom:10px; padding-bottom:9px; }}
      .hero h1 {{ font-size:22pt; }}
      .position {{ font-size:10.8pt; }}
      .meta, .contacts {{ font-size:7.9pt; }}
      .intro {{ margin-bottom:6px; }}
      .intro p {{ margin-bottom:5px; }}
      h2 {{ margin:11px 0 6px; font-size:9.2pt; }}
      h3.job-title {{ margin:10px 0 4px; }}
      .job-name {{ font-size:9.7pt; }}
      .job-dates {{ font-size:7.8pt; }}
      p {{ margin-bottom:4.2px; }}
      ul {{ margin:4px 0 6px; padding-left:16px; }}
      li {{ margin-bottom:3.1px; }}
      .print-page-break {{ display:block; break-before:page; page-break-before:always; height:0; }}
    }}
    @media screen and (max-width:650px) {{
      .resume {{ padding:20px; margin:10px; }}
      .hero h1 {{ font-size:26px; }}
      .position {{ font-size:14px; }}
      .job-title {{ display:block !important; }}
      .job-dates {{ display:block; margin-top:4px; }}
      .site-actions {{ margin:10px 10px 0; }}
    }}
  </style>
</head>
<body>
  <nav class="site-actions"><a href="latest.pdf" aria-label="Скачать резюме в PDF">Скачать PDF ↧</a></nav>
  <article class="resume">
    <header class="hero">
      <h1>{name}</h1>
      <p class="position">{position}</p>
      <p class="meta">{meta}</p>
      <p class="contacts">{contact}</p>
    </header>
    <section class="intro">{intro}</section>
    <main>
      <h2>Опыт</h2>
      {experience}
    </main>
  </article>
</body>
</html>
"""

rendered = HTML_DOCUMENT.format(
    name=html.escape(name),
    position=html.escape(position),
    meta=html.escape(meta),
    contact=md.renderInline(contact),
    intro=md.render(intro),
    experience=md.render(experience),
)
(ROOT / "index.html").write_text(rendered, encoding="utf-8")
HTML(string=rendered, base_url=str(ROOT)).write_pdf(str(ROOT / "latest.pdf"))
pages = len(PdfReader(str(ROOT / "latest.pdf")).pages)
if pages > 2:
    raise RuntimeError(f"Resume exceeded the 2-page A4 limit: got {pages} pages")
print(f"Generated index.html and latest.pdf ({pages} page(s), A4)")
