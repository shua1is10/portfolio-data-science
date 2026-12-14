# Plantilla de contenido para un CV. Copia este archivo como content/<empresa>.py y corre:
#   tools/resume-builder/render.sh <empresa> en     (o "es" para etiquetas en español)
#
# Texto con negritas: las listas de "profile" y de cada viñeta mezclan cadenas normales con
# B("texto"), que se muestra en negrita.
B = lambda t: (t,)

C = dict(
    # Titular bajo el nombre y texto del pie de página
    title="Senior Data Analyst · Business Intelligence & Reporting",
    footer="Joshua Sánchez · Business Intelligence & Reporting",

    # Resumen profesional (4-6 líneas en la hoja)
    profile=["Data professional with ", B("3+ years in business intelligence"), ", ..."],

    # (empresa, descriptor, fechas, puesto, [viñetas])
    jobs=[
        ("Buk", "HR Tech · Mexico & LATAM", "Apr 2026 — Present", "Business Operations Analyst, Marketing", [
            ["Built ", B("automated BI dashboards"), " that ..."],
        ]),
    ],

    # (etiqueta del grupo, [habilidades]); 4-5 grupos caben bien
    groups=[
        ("BI & Reporting", ["Power BI (DAX)", "Data modeling"]),
    ],

    # Opcional: 0, 1 o 2 proyectos (nombre, descripción). Con [] o sin la clave no se muestra la sección.
    projects=[
        ("YouTube Topic Intelligence", "Python pipeline on the YouTube Data API v3 ..."),
    ],

    # Opcional: título de la sección de educación (por defecto "Education" / "Educación")
    edu_title="Education & Certifications",

    # (institución, fecha, título, detalle)
    edu=[
        ("UNITEC", "Nov 2025", "B.Eng. in Data Science", "Universidad Tecnológica de México"),
    ],
)
