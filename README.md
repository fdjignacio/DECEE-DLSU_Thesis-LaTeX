# DECEE DLSU Thesis Paper LaTeX Format

LaTeX template for DLSU theses, based on DLSUdtp_out (version 2020.10.22).

## Where to work

Inside `DLSUdtp_out/_LaTeX/`, edit `manuscript/00config.tex` for all thesis metadata, author names, document switches, bibliography style, and partial-build settings. Write the manuscript in the M-prefixed files and the appendices in the A-prefixed files. Each series is numbered independently with two digits; 00config.tex remains the separate configuration file. Compile **document.tex** from `_LaTeX/`, not the individual files. The `format/` directory contains the original formatting engine; it normally does not need editing.

```text
_LaTeX/
  document.tex
  document_with_extra_guides_in_the_appendices.tex
  manuscript/
    00config.tex
    M01abstract.tex
    M02acknowledgment.tex
    M03abbreviation.tex
    M04notation.tex
    M05glossary.tex
    M06introduction.tex
    M07literature_review.tex
    M08theoretical_considerations.tex
    M09design_considerations.tex
    M10methodology.tex
    M11results_and_discussions.tex
    M12conclusions.tex
    M13references.bib
    A01ethics_clearance.tex
    A02answers_to_questions.tex
    A03revisions_to_the_proposal.tex
    A04revisions_to_the_final.tex
    A05usage_examples.tex
    A06publication.tex
    A07vita.tex
    A08article_papers.tex
  format/
  figure/
  code/
  reference/
  article_forum_paper.tex
```

File M01 is the abstract; the legacy final-manuscript layout prints acknowledgment before abstract. File A01 loads the ethics-clearance PDF, which remains in `figure/`; file A08 embeds the separately compiled article PDF. File numbering describes source order within each series, not the generated chapter or appendix number (optional sections may be omitted). Generated front matter (title, defense and approval sheets, lists) remains assembled by the original engine. The research article is an independent LaTeX entry point and shares the relocated bibliography.

## Compile locally

From `DLSUdtp_out/_LaTeX/`, run:

```sh
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
bibtex document
makeindex document
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
```

The existing GitHub Actions workflow still builds `document.tex` in the same directory and uploads `document.pdf`; auxiliary file paths were updated for the numbered files, and the index is generated with makeindex. Supplied example PDFs are retained unchanged; compile to regenerate the manuscript PDF. The extra-guides entry point requires six external PDFs absent from the original archive (see `format/extra_guides.ltx`). The normal manuscript does not require them.

The original sample metadata, chapter text, layout, and default switches remain intact. This is a structural refactor, not verification of current university formatting requirements.
