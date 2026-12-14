# Generador de CVs

Genera versiones del CV adaptadas a cada vacante con la misma estética del portafolio (colores, tipografía y layout de `docs/design-system.json`). De un solo archivo de contenido salen tres formatos:

- `output/resume-<empresa>.html`: la versión original. Se puede abrir en Chrome e imprimir como PDF.
- `output/resume-<empresa>.pdf`: impreso con Chrome headless, en tamaño A4.
- `output/resume-<empresa>.docx`: versión editable en Word con el mismo diseño. Usa Helvetica Neue, porque Inter no siempre está instalada.

Soporta CVs de una página (formato simple) y de varias páginas (`pages`); ver `build_resume.py`.

## Preparación (una sola vez)

```bash
python3 -m venv tools/resume-builder/.venv
```

```bash
tools/resume-builder/.venv/bin/pip install -r tools/resume-builder/requirements.txt
```

También necesitas Google Chrome instalado en `/Applications`, que se usa para imprimir el PDF.

## Crear un CV para una vacante

1. Copia la plantilla con el nombre de la empresa:

```bash
cp tools/resume-builder/content/_template.py tools/resume-builder/content/empresa.py
```

2. Edita el contenido: titular, resumen, viñetas, habilidades, proyecto y educación.
3. Genera los tres formatos. El segundo argumento es el idioma de las etiquetas (`en` o `es`):

```bash
tools/resume-builder/render.sh empresa en
```

El script avisa si el PDF ocupa más hojas de las que tiene el diseño. Deja vistas previas del HTML y del Word en `tools/resume-builder/.preview/`, que está ignorada por git.

## Archivos

| Archivo | Qué hace |
|---|---|
| `build_resume.py` | Construye el HTML y el Word a partir de un archivo de contenido |
| `render.sh` | Corre `build_resume.py`, imprime el PDF, revisa que sea una hoja y genera vistas previas |
| `resume.css` | Estilos del CV (A4, tipografía Inter, colores del design system) |
| `content/_template.py` | Plantilla comentada del formato de contenido |
| `content/*.py` | Contenido de cada CV adaptado (privado, ignorado por git) |
| `sources/` | Inventarios de proyectos (privados, ignorados por git) |
| `output/` | CVs generados (privados, ignorados por git) |

## Privacidad

El repositorio es público. Por eso git ignora `content/` (salvo la plantilla), `sources/`, `output/`, `.preview/` y cualquier `public/resume-*`: los CVs por vacante y los detalles internos de proyectos nunca se suben ni se publican con el sitio. Antes de hacer push, `git status` no debe mostrar ninguno de esos archivos.
