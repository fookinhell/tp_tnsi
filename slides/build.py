"""
Assemble les slides separees en un seul fichier presentation.html.

Usage :
    python build.py

Le fichier genere peut etre ouvert directement dans un navigateur,
sans avoir besoin de serveur local.
"""
from pathlib import Path

ROOT = Path(__file__).parent


def build():
    # Lire le template (index.html)
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")

    # Inliner le CSS
    css_file = ROOT / "css" / "slides.css"
    css = css_file.read_text(encoding="utf-8")
    html = html.replace(
        '<link rel="stylesheet" href="css/slides.css">',
        f"<style>\n{css}\n</style>",
    )

    # Collecter et injecter les slides
    slide_dir = ROOT / "content"
    slide_files = sorted(slide_dir.glob("*.html"))
    slides_html = "\n\n".join(f.read_text(encoding="utf-8") for f in slide_files)
    html = html.replace(
        "<!-- Les slides sont chargees dynamiquement depuis content/ -->",
        slides_html,
    )

    # Inliner le JS
    js_file = ROOT / "js" / "slides.js"
    js = js_file.read_text(encoding="utf-8")
    html = html.replace(
        '<script src="js/slides.js"></script>',
        f"<script>\n{js}\n</script>",
    )

    output = ROOT / "presentation.html"
    output.write_text(html, encoding="utf-8")
    print(f"Fichier genere : {output}")


if __name__ == "__main__":
    build()
