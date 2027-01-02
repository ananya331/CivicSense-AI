# Rebuild the two guides

Use the repository root in Windows PowerShell. This separate environment is optional. No guide dependency belongs in the application image.

```powershell
$v = Join-Path $env:LOCALAPPDATA 'CivicSense-AI\guide-tools'
py -3.12 -m venv $v
& "$v\Scripts\python.exe" -m pip install reportlab==5.2.0 pymupdf==2.3
& "$v\Scripts\python.exe" docs/study/build.py
```

Edit chapters.txt (title and two teaching paragraphs separated by vertical bars), questions.txt (one question and answer per line), docs/HANDOFF.md and the dated evidence, examples and diagrams in build.py. Use aggregate figures only. The generator reads the included public previews and selected code excerpts, writes CivicSense_AI_Complete_Project_and_Interview_Guide.pdf and CivicSense_AI_Quick_Interview_Revision.pdf locally at the repository root, renders all pages and checks bounds, bookmarks and question counts. Review output visually before distribution. Copy the final local PDFs separately during the authorized final backup. The source bundle permits regeneration without a subscription.
