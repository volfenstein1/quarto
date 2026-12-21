"""Regenerate the HTML page's SVGs from the TikZ in the explanatory article.

Requires pdflatex (with the manuscript's TeX packages) and pdftocairo.
Run from any directory; ordinary Quarto builds use the committed SVGs.
"""

from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "four-edges-and-the-least-reeb-period.qmd").read_text()
header = source.split("      text: |\n", 1)[1].split("\n---", 1)[0]
header = "\n".join(line[8:] for line in header.splitlines())
# Only drawing styles and math definitions are needed for standalone figures.
definitions = header.split(r"\setlength", 1)[0]
styles = header.split(r"\tikzset", 1)[1].split(r"\newenvironment", 1)[0]
preamble = (
    r"\documentclass[border=8pt]{standalone}" "\n"
    r"\usepackage{amsmath,amssymb,mathpazo}" "\n"
    + definitions + "\n" + r"\tikzset" + styles
)
output = ROOT / "assets" / "weinstein"
output.mkdir(parents=True, exist_ok=True)
blocks = re.findall(r"```\{=latex\}\n(.*?)\n```", source, re.S)
with tempfile.TemporaryDirectory(prefix="weinstein-figures-") as temporary:
    work = Path(temporary)
    for block in blocks:
        name = re.search(r"\\figcap\{([^}]+)\}", block).group(1)
        picture = re.search(
            r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", block, re.S
        ).group()
        tex = work / f"{name}.tex"
        tex.write_text(preamble + "\n\\begin{document}\n" + picture + "\n\\end{document}\n")
        result = subprocess.run(
            ["pdflatex", "-halt-on-error", "-interaction=nonstopmode", tex.name],
            cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        if result.returncode:
            raise RuntimeError(f"{name}:\n{result.stdout[-6000:]}")
        subprocess.run(
            ["pdftocairo", "-svg", str(work / f"{name}.pdf"), str(output / f"{name}.svg")],
            check=True,
        )
        print(f"Rendered {name}.svg", flush=True)
