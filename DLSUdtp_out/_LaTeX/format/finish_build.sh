#!/bin/sh
# Run after the initial pdfLaTeX pass, from _LaTeX/.
set -eu
# Follow active auxiliary files, not stale unrelated chapter files.
if awk '
  function scan(file, line, child) {
    if (seen[file]++) return
    while ((getline line < file) > 0) {
      if (line ~ /^\\citation[[:space:]]*\{/) found=1
      if (line ~ /^\\@input\{[^}]+\}/) {
        child=line
        sub(/^\\@input\{/, "", child)
        sub(/\}.*/, "", child)
        scan(child)
      }
    }
    close(file)
  }
  BEGIN {scan("document.aux"); exit !found}
' </dev/null; then
  bibtex document
else
  echo 'No citations in active auxiliary files; skipping BibTeX.'
  rm -f document.bbl document.blg
fi
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
if [ -s document.idx ] && grep -q '^\\indexentry' document.idx; then
  makeindex document
else
  echo 'No index entries; skipping makeindex.'
  rm -f document.ind document.ilg
fi
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
