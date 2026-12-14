"""
build_resume.py <content.py> <output-base> [--lang en|es]
Genera <output-base>.html y <output-base>.docx con el estilo del CV del portafolio
(resume.css, basado en docs/design-system.json). El PDF se imprime desde el HTML con
render.sh. Ver README.md y content/_template.py para el formato de contenido.

Dos formatos de contenido:
  - Simple (1 página): title, footer, profile, jobs, groups, projects, edu, edu_title.
  - Multipágina: title, footer y pages = [{"main": [secciones], "aside": [secciones]}, ...]
    donde cada sección es (titulo, tipo, datos) y tipo es:
      "text"     -> datos: lista de segmentos (cadenas y B("negrita"))
      "jobs"     -> datos: [(nombre, descriptor, fechas, puesto o "", [viñetas])]
      "groups"   -> datos: [(etiqueta, [habilidades])]
      "projects" -> datos: [(nombre, descripción)]  (formato compacto de barra lateral)
      "edu"      -> datos: [(institución, fecha, título, detalle[, url de verificación])]
"""
import html, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

content_path, out_base = sys.argv[1], sys.argv[2]
lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "en"
ns = {}
exec(Path(content_path).read_text(encoding="utf-8"), ns)
C = ns["C"]

T = {
    "en": dict(summary="Professional Summary", exp="Experience", skills="Core Skills",
               proj1="Featured Project", projn="Featured Projects", edu="Education",
               city="Mexico City", phone="+52 55 8354 3168"),
    "es": dict(summary="Perfil Profesional", exp="Experiencia Profesional", skills="Competencias Clave",
               proj1="Proyecto Destacado", projn="Proyectos Destacados", edu="Educación",
               city="Ciudad de México", phone="55 8354 3168"),
}[lang]
EMAIL = "joshuaisan17o@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/joshua-ismael-s%C3%A1nchez-reyes-903abb270/"
SITE = "https://www.joshuasanchezds.com"

# Formato simple -> una página genérica
if "pages" in C:
    pages = C["pages"]
else:
    projects = C.get("projects") or []
    aside = [(T["skills"], "groups", C["groups"])]
    if projects:
        aside.append((T["proj1"] if len(projects) == 1 else T["projn"], "projects", projects))
    aside.append((C.get("edu_title", T["edu"]), "edu", C["edu"]))
    pages = [dict(main=[(T["summary"], "text", C["profile"]), (T["exp"], "jobs", C["jobs"])], aside=aside)]

# ------------------------------------------------------------------ HTML
e = lambda t: html.escape(t, quote=False)
def segs(ss):
    return "".join(f'<strong class="hl">{e(s[0])}</strong>' if isinstance(s, tuple) else e(s) for s in ss)

def html_section(title, kind, data):
    out = [f'      <section>\n        <h2 class="sec-title">{e(title)}</h2>\n']
    if kind == "text":
        out.append(f'        <p class="profile-text">{segs(data)}</p>\n')
    elif kind == "jobs":
        for co, typ, date, role, bl in data:
            out.append(f'''        <div class="exp-entry">
          <div class="exp-top">
            <div><span class="exp-company">{e(co)}</span><span class="exp-type">{e(typ)}</span></div>
            <span class="exp-date">{e(date)}</span>
          </div>
''' + (f'          <p class="exp-role">{e(role)}</p>\n' if role else '<div style="height:3px"></div>\n') +
            '          <ul class="exp-bullets">\n' + "".join(f"            <li>{segs(b)}</li>\n" for b in bl) +
            '          </ul>\n        </div>\n')
    elif kind == "groups":
        for lab, items in data:
            out.append(f'        <div class="skill-group">\n          <p class="skill-label">{e(lab)}</p>\n          <div class="badges">'
                       + "".join(f'<span class="badge">{e(i)}</span>' for i in items) + '</div>\n        </div>\n')
    elif kind == "projects":
        for i, (n, t) in enumerate(data):
            style = '' if i == 0 else ' style="margin-top:3mm"'
            out.append(f'        <p class="proj-name"{style}>{e(n)}</p>\n        <p class="proj-text">{e(t)}</p>\n')
        out.append(f'        <a class="proj-link" href="{SITE}" target="_blank" style="display:inline-block;margin-top:2px">joshuasanchezds.com ↗</a>\n')
    elif kind == "edu":
        out.append('        <div class="edu-list">\n')
        for item in data:
            inst, yr, deg, sub = item[:4]
            link = item[4] if len(item) > 4 else None
            sub_html = e(sub) if sub else ""
            if link:
                sub_html += (" · " if sub else "") + f'<a href="{e(link)}" target="_blank" style="color:var(--blue);text-decoration:none">{"Verify" if lang == "en" else "Verificar"} ↗</a>'
            out.append(f'''          <div>
            <div class="edu-row"><span class="edu-inst">{e(inst)}</span><span class="edu-year">{e(yr)}</span></div>
            <p class="edu-degree">{e(deg)}</p>
''' + (f'            <p class="edu-sub">{sub_html}</p>\n' if sub_html else '') + '          </div>\n')
        out.append('        </div>\n')
    else:
        raise ValueError(f"Tipo de sección desconocido: {kind}")
    out.append('      </section>\n')
    return "".join(out)

css = (Path(__file__).parent / "resume.css").read_text(encoding="utf-8")
if len(pages) > 1:
    css += """
    /* Multipágina: una hoja A4 por .page */
    .page + .page { margin-top: 24px; }
    @media print {
      .page { page-break-after: always; break-after: page; height: 297mm; overflow: hidden; }
      .page:last-child { page-break-after: auto; break-after: auto; }
      .page + .page { margin-top: 0; }
    }
    .page-cont { display: flex; justify-content: space-between; align-items: baseline;
      border-bottom: 0.6px solid var(--divider); padding-bottom: 3mm; }
    .page-cont .hd-name { font-size: 13pt; }
    .page-cont .hd-title { font-size: 8.5pt; margin-top: 0; color: var(--sub); }
"""

header = f'''  <header>
    <div class="hd-wrap">
      <div>
        <h1 class="hd-name">Joshua Sánchez</h1>
        <p class="hd-title">{e(C["title"])}</p>
      </div>
      <div class="hd-contact">
        <p>{T["phone"]} &nbsp;·&nbsp; <a href="mailto:{EMAIL}">{EMAIL}</a> &nbsp;·&nbsp; {T["city"]}</p>
        <p style="margin-top: 1px;">
          <a href="{LINKEDIN}" target="_blank">linkedin.com/in/joshuasanchez</a>
          &nbsp;·&nbsp;
          <a href="{SITE}" target="_blank">joshuasanchezds.com</a>
        </p>
      </div>
    </div>
    <div class="divider-h"></div>
  </header>
'''
h = [f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Joshua Sánchez — {e(C["title"])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
{css}
  </style>
</head>
<body>
''']
for pi, pg in enumerate(pages):
    h.append('<div class="page">\n')
    if pi == 0:
        h.append(header)
    else:
        h.append(f'''  <header class="page-cont">
    <div><span class="hd-name">Joshua Sánchez</span></div>
    <p class="hd-title">{e(C["title"])} · {pi + 1}/{len(pages)}</p>
  </header>
''')
    h.append('  <div class="body-grid"' + ('' if pi == 0 else ' style="margin-top:5mm"') + '>\n    <main>\n')
    h.extend(html_section(*s) for s in pg["main"])
    h.append('    </main>\n\n    <aside>\n')
    h.extend(html_section(*s) for s in pg["aside"])
    h.append(f'''    </aside>
  </div>

  <div class="page-footer">
    <span>{e(C["footer"])}</span>
    <span>joshuasanchezds.com</span>
  </div>
</div>
''')
h.append('</body>\n</html>\n')
Path(out_base + ".html").write_text("".join(h), encoding="utf-8")

# ------------------------------------------------------------------ DOCX
BLUE = RGBColor(0x00, 0x71, 0xE3); BLACK = RGBColor(0x1D, 0x1D, 0x1F)
MID = RGBColor(0x3A, 0x3A, 0x3C); SUB = RGBColor(0x6E, 0x6E, 0x73); FONT = "Helvetica Neue"

doc = Document()
sec = doc.sections[0]
sec.page_width = Mm(210); sec.page_height = Mm(297)
sec.top_margin = Mm(10.5); sec.bottom_margin = Mm(9); sec.left_margin = Mm(13); sec.right_margin = Mm(13)
st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(8)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(0); st.paragraph_format.space_before = Pt(0)

def run(p, text, size=8, color=MID, bold=False, spacing=None, caps=False, link=None):
    if link:
        rid = p.part.relate_to(link, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        hl = OxmlElement("w:hyperlink"); hl.set(qn("r:id"), rid); p._p.append(hl)
        r = p.add_run(text); hl.append(r._r)
    else:
        r = p.add_run(text)
    f = r.font; f.name = FONT; f.size = Pt(size); f.color.rgb = color; f.bold = bold; f.all_caps = caps; f.underline = False
    r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), FONT)
    if spacing is not None:
        sp = OxmlElement("w:spacing"); sp.set(qn("w:val"), str(spacing)); r._r.get_or_add_rPr().append(sp)
    return r

def para(c, before=0, after=0, line=None, align=None, indent=None, hanging=None):
    p = c.add_paragraph(); pf = p.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    if line: pf.line_spacing = line
    if align is not None: p.alignment = align
    if indent is not None: pf.left_indent = Pt(indent)
    if hanging is not None: pf.first_line_indent = Pt(-hanging)
    return p

def bottom_border(p, sz=4, space=2):
    pPr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
    for k, v in (("val", "single"), ("sz", str(sz)), ("space", str(space)), ("color", "D2D2D7")): bt.set(qn("w:" + k), v)
    b.append(bt); pPr.append(b)

def shade(r):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), "F2F2F7")
    r._r.get_or_add_rPr().append(s)

def rich(p, ss):
    for s in ss:
        run(p, s[0], color=BLACK, bold=True) if isinstance(s, tuple) else run(p, s)

def table(widths):
    t = doc.add_table(rows=1, cols=len(widths)); t.autofit = False
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for x in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + x); el.set(qn("w:val"), "nil"); b.append(el)
    tblPr.append(b)
    m = OxmlElement("w:tblCellMar")
    for x in ("top", "bottom", "left", "right"):
        el = OxmlElement("w:" + x); el.set(qn("w:w"), "0"); el.set(qn("w:type"), "dxa"); m.append(el)
    tblPr.append(m)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(w / 635)))
    for c, w in zip(t.rows[0].cells, widths): c.width = w
    return t

def docx_section(cell, title, kind, data, first, main):
    p = para(cell, before=0 if first else 12, after=5)
    run(p, title, size=6.2, color=BLUE, bold=True, caps=True, spacing=20); bottom_border(p)
    if kind == "text":
        p = para(cell, line=1.3); rich(p, data)
    elif kind == "jobs":
        for i, (co, typ, date, role, bl) in enumerate(data):
            p = para(cell, before=0 if i == 0 else 10)
            p.paragraph_format.tab_stops.add_tab_stop(Mm(116) if main else Mm(61), alignment=2)
            run(p, co, size=8.8, color=BLACK, bold=True); run(p, "  " + typ, size=6.7, color=SUB); run(p, "\t" + date, size=6.7, color=SUB)
            p = para(cell, before=1, after=2)
            if role: run(p, role, size=7.2)
            for b in bl:
                p = para(cell, after=1.8, line=1.2, indent=9, hanging=9); run(p, "—  ", size=7, color=BLUE); rich(p, b)
    elif kind == "groups":
        for i, (lab, items) in enumerate(data):
            p = para(cell, before=0 if i == 0 else 8, after=2); run(p, lab, size=6.7, color=SUB, bold=True, caps=True, spacing=8)
            p = para(cell, line=1.75)
            for j, it in enumerate(items):
                shade(run(p, " " + it.replace(" ", " ") + " ", size=6.3, color=BLACK))
                if j < len(items) - 1: run(p, "  ", size=6.3)
    elif kind == "projects":
        for i, (n, t) in enumerate(data):
            p = para(cell, before=0 if i == 0 else 6, after=1); run(p, n, size=7.2, color=BLACK, bold=True)
            p = para(cell, after=2, line=1.25); run(p, t, size=6.7)
        p = para(cell); run(p, "joshuasanchezds.com ↗", size=6.7, color=BLUE, bold=True, link=SITE)
    elif kind == "edu":
        for i, item in enumerate(data):
            inst, yr, deg, sub = item[:4]
            link = item[4] if len(item) > 4 else None
            p = para(cell, before=0 if i == 0 else 8); p.paragraph_format.tab_stops.add_tab_stop(Mm(61), alignment=2)
            run(p, inst, size=7.2, color=BLACK, bold=True); run(p, "\t" + yr, size=6.7, color=SUB)
            p = para(cell); run(p, deg, size=7.2)
            if sub or link:
                p = para(cell)
                if sub: run(p, sub, size=6.7, color=SUB)
                if link:
                    if sub: run(p, " · ", size=6.7, color=SUB)
                    run(p, ("Verify" if lang == "en" else "Verificar") + " ↗", size=6.7, color=BLUE, link=link)

for pi, pg in enumerate(pages):
    if pi == 0:
        hd = table((Mm(100), Mm(84))); hd.alignment = WD_TABLE_ALIGNMENT.CENTER
        Lc, Rc = hd.rows[0].cells
        p = Lc.paragraphs[0]; run(p, "Joshua Sánchez", size=22, color=BLUE, bold=True, spacing=-12)
        p = para(Lc, before=2); run(p, C["title"], size=10.5, color=BLACK)
        p = Rc.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p.paragraph_format.space_before = Pt(4)
        run(p, T["phone"] + "  ·  ", size=7.2, color=SUB); run(p, EMAIL, size=7.2, color=BLUE, link="mailto:" + EMAIL)
        run(p, "  ·  " + T["city"], size=7.2, color=SUB)
        p = para(Rc, before=2, align=WD_ALIGN_PARAGRAPH.RIGHT)
        run(p, "linkedin.com/in/joshuasanchez", size=7.2, color=BLUE, link=LINKEDIN)
        run(p, "  ·  ", size=7.2, color=SUB); run(p, "joshuasanchezds.com", size=7.2, color=BLUE, link=SITE)
        p = para(doc, after=12); bottom_border(p, space=8)
    else:
        p = para(doc); p.add_run().add_break(WD_BREAK.PAGE)
        p = para(doc, after=10); run(p, "Joshua Sánchez", size=13, color=BLUE, bold=True)
        run(p, f"   {C['title']} · {pi + 1}/{len(pages)}", size=8.5, color=SUB); bottom_border(p, space=6)
    bd = table((Mm(123), Mm(61))); M, A = bd.rows[0].cells
    tcPr = M._tc.get_or_add_tcPr(); mar = OxmlElement("w:tcMar"); x = OxmlElement("w:right")
    x.set(qn("w:w"), str(int(7 / 25.4 * 1440))); x.set(qn("w:type"), "dxa"); mar.append(x); tcPr.append(mar)
    M._tc.remove(M.paragraphs[0]._p); A._tc.remove(A.paragraphs[0]._p)
    for i, s in enumerate(pg["main"]): docx_section(M, *s, first=(i == 0), main=True)
    for i, s in enumerate(pg["aside"]): docx_section(A, *s, first=(i == 0), main=False)
doc.save(out_base + ".docx")
print("ok")
