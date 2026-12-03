# krishk2.github.io

Resume pages for Krishna Koushik Padigala.

| Page | URL |
|---|---|
| General resume | https://krishk2.github.io/resume/ |
| Nasdaq | https://krishk2.github.io/nasdaq/resume/ |
| Honeywell | https://krishk2.github.io/honeywell/resume/ |

## Add or update a resume

1. Build a **public** PDF of the resume, without the phone number. The script refuses PDFs that contain one.
2. Publish it:

   ```bash
   python tools/publish.py <company>/resume path/to/resume.pdf --push
   ```

   The page goes live at `https://krishk2.github.io/<company>/resume/` in about a minute. Running the same command again updates it.

Company pages are hidden from search engines by default. Add `--index` for the general resume. To remove a page, delete its folder, then commit and push.

Needs `pip install pymupdf pillow`.
