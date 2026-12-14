#!/bin/zsh
# render.sh <nombre> [en|es]
# Genera public/resume-<nombre>.{html,docx,pdf} a partir de content/<nombre>.py,
# imprime el PDF con Chrome headless y confirma que quede en una sola hoja.
# Las vistas previas (PNG del HTML y del Word) quedan en tools/resume-builder/.preview/.
set -euo pipefail

NAME=${1:?Uso: render.sh <nombre> [en|es]}
LANG_CODE=${2:-en}
HERE=${0:A:h}
REPO=${HERE:h:h}
PY=$HERE/.venv/bin/python
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT=$HERE/output/resume-$NAME
PREVIEW=$HERE/.preview

[[ -x $PY ]] || { echo "Falta el entorno: python3 -m venv $HERE/.venv && $HERE/.venv/bin/pip install -r $HERE/requirements.txt"; exit 1; }
[[ -f $HERE/content/$NAME.py ]] || { echo "No existe content/$NAME.py"; exit 1; }

$PY $HERE/build_resume.py $HERE/content/$NAME.py $OUT --lang $LANG_CODE
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=5000 \
  --print-to-pdf=$OUT.pdf "file://$OUT.html" 2>/dev/null

PAGES=$(python3 -c "import re,sys;print(len(re.findall(rb'/Type\s*/Page[^s]',open(sys.argv[1],'rb').read())))" $OUT.pdf)
echo "PDF: $PAGES página(s)"
EXPECTED=$(python3 -c "import sys;s=open(sys.argv[1]).read();print(s.count(\"<div class=\\\"page\\\">\"))" $OUT.html)
[[ $PAGES == $EXPECTED ]] || echo "AVISO: el PDF tiene $PAGES hoja(s) y el diseño espera $EXPECTED; recorta contenido."

mkdir -p $PREVIEW
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=794,1180 --virtual-time-budget=5000 \
  --screenshot=$PREVIEW/$NAME-html.png "file://$OUT.html" 2>/dev/null
qlmanage -t -s 1200 -o $PREVIEW $OUT.docx >/dev/null 2>&1 && mv -f $PREVIEW/resume-$NAME.docx.png $PREVIEW/$NAME-docx.png
echo "Listo: tools/resume-builder/output/resume-$NAME.{html,docx,pdf} · vistas previas en tools/resume-builder/.preview/"
