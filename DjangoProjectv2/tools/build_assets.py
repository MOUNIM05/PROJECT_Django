"""Rebuild the bundled browser assets from packages in a local npm directory."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = Path(sys.argv[1]).resolve() / 'node_modules'
OUT = ROOT / 'stat_app/static/stat_app'
KATEX = MODULES / 'katex/dist'

(OUT / 'katex/fonts').mkdir(parents=True, exist_ok=True)
subprocess.run([
    'node', MODULES / 'tailwindcss/lib/cli.js', '--minify',
    '--config', 'tools/tailwind.config.js',
    '--input', MODULES / 'tailwindcss/tailwind.css',
    '--output', OUT / 'statlab.css',
], cwd=ROOT, check=True)
shutil.copyfile(MODULES / 'tailwindcss/LICENSE', OUT / 'tailwind-LICENSE.txt')
shutil.copyfile(MODULES / 'katex/LICENSE', OUT / 'katex/LICENSE.txt')
for path in ('katex.min.js', 'contrib/auto-render.min.js'):
    shutil.copy(KATEX / path, OUT / 'katex')

# All supported browsers use WOFF2. Keep only the font files referenced by CSS.
css = (KATEX / 'katex.min.css').read_text(encoding='utf-8')
css = re.sub(r',url\(fonts/[^)]+\.(?:woff|ttf)\) format\("[^"]+"\)', '', css)
for font in re.findall(r'url\((fonts/[^)]+)\)', css):
    shutil.copyfile(KATEX / font, OUT / 'katex' / font)
(OUT / 'katex/katex.min.css').write_text(css, encoding='utf-8')
