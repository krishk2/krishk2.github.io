"""Publish a resume PDF as a page on krishk2.github.io.

Usage (run from anywhere):
    python tools/publish.py nasdaq/resume path/to/resume.pdf
    python tools/publish.py nasdaq/resume path/to/resume.pdf --push
    python tools/publish.py resume path/to/resume.pdf --index --push

    <path>       where the page lives: krishk2.github.io/<path>/
    <pdf>        the resume to publish (must not contain a phone number)
    --headline   one line under your name (has a sensible default)
    --index      let search engines list the page. Off by default, so a
                 company-specific resume doesn't show up when people google you.
    --push       commit and push, so the page goes live in about a minute

Needs: pip install pymupdf pillow
"""

import argparse
import html
import io
import pathlib
import re
import shutil
import subprocess
import sys

import fitz  # PyMuPDF
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://krishk2.github.io"
PDF_NAME = "Krishna_Koushik_Padigala_Resume.pdf"
DEFAULT_HEADLINE = "Agentic AI · RAG · GenAI Automation — final-year B.Tech CSE, RGUKT RK Valley"
# Indian mobile numbers, with or without +91. Public pages must never carry one.
PHONE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")


def render_images(page, out_dir):
    """Write resume.png (page preview) and og.jpg (1200x630 link-preview card)."""
    pix = page.get_pixmap(dpi=200, colorspace=fitz.csGRAY)
    preview = Image.open(io.BytesIO(pix.tobytes("png"))).quantize(colors=16)
    preview.save(out_dir / "resume.png", optimize=True)

    top = fitz.Rect(0, 0, page.rect.width, page.rect.width * 630 / 1200)
    card = page.get_pixmap(dpi=200, clip=top)
    Image.open(io.BytesIO(card.tobytes("png"))).convert("RGB").resize(
        (1200, 630), Image.LANCZOS).save(out_dir / "og.jpg", quality=82, optimize=True)
    return pix.width, pix.height


def main():
    ap = argparse.ArgumentParser(description="Publish a resume PDF on krishk2.github.io")
    ap.add_argument("path", help="e.g. nasdaq/resume")
    ap.add_argument("pdf", help="the resume PDF to publish")
    ap.add_argument("--headline", default=DEFAULT_HEADLINE)
    ap.add_argument("--index", action="store_true", help="allow search engines to index the page")
    ap.add_argument("--push", action="store_true", help="commit and push to go live")
    args = ap.parse_args()

    path = args.path.strip("/")
    if not re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)*", path) or path.split("/")[0] == "tools":
        sys.exit("path must be lowercase letters, digits and hyphens, e.g. nasdaq/resume")

    doc = fitz.open(args.pdf)
    if PHONE.search("".join(page.get_text() for page in doc)):
        sys.exit("Refusing to publish: this PDF contains a phone number. Build the public copy without it.")

    out_dir = ROOT / path
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(args.pdf, out_dir / PDF_NAME)
    width, height = render_images(doc[0], out_dir)

    url = f"{SITE}/{path}/"
    page = (ROOT / "tools" / "template.html").read_text(encoding="utf-8")
    for key, value in {
        "{{URL}}": url,
        "{{HEADLINE}}": html.escape(args.headline),
        "{{ROBOTS}}": "index, follow" if args.index else "noindex, nofollow",
        "{{PDF}}": PDF_NAME,
        "{{IMG_W}}": str(width),
        "{{IMG_H}}": str(height),
    }.items():
        page = page.replace(key, value)
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {out_dir}")

    if args.push:
        git = ["git", "-C", str(ROOT)]
        subprocess.run(git + ["add", path], check=True)
        subprocess.run(git + ["commit", "-m", f"Publish resume at /{path}/"], check=True)
        subprocess.run(git + ["push"], check=True)
        print(f"Pushed. Live in about a minute at {url}")
    else:
        print(f"Commit and push to publish at {url}")


if __name__ == "__main__":
    main()
