# Thesis Configurator V3

Apply this update on top of Configuration V2 and the original root launcher. Copy the files into the repository root, maintaining paths. The existing `manuscript/00config.tex` is **not replaced**. Launch the existing `.bat` file, or run `python thesis_configurator.py` (Python 3.9+ with Tkinter). No pip installs required.

The academic selectors are editable dropdowns (except the fixed document type and signatory title choices). The college changes available departments and degree choices; degree type filters degree choices. Known degrees fill a manuscript abbreviation; custom programs require a manually entered abbreviation. Bachelor of Science in Electronics and Communications Engineering is migrated in the UI to Electronics Engineering; save to apply. Graduate/doctoral flags are derived from the degree type. The original graduate and undergraduate formats remain engineering-template formats, not certified formats for other colleges. The catalog is an offline starter list, not an exhaustive or authoritative registrar registry. Display abbreviations are conventional manuscript labels rather than guaranteed registrar codes. Some specialized and graduate programs are not included; enter them manually and check the college's requirements. School of Lifelong Learning is a continuing-education unit and has no invented degree/department presets. Laguna-only School of Innovation and Sustainability is excluded. The DECEE department name is based on the user's correction, as the older site still lists the former name.

The original `format/approval.ltx` lines 2–31 and 87–94 confirm RASD variables print as Department Chair in the unsigned graduate final approval sheet; the GUI hides them otherwise. Existing values are retained, including hidden examiners.

## Appendices

- Existing V2 configs without `appendices` use the eight original appendix definitions. Add or remove entries under Partial build; Save configuration registers the list. Removing does not delete the source file. Adding a new appendix creates a body-only file immediately; commit both the new file and `00config.tex` if desired. Existing custom files must be under `manuscript/` with a unique numbered stem such as `A09_test_results.tex`; custom files should not contain their own `\chapter` command. Original built-ins keep their existing heading/label logic and publication/vita switches. Custom appendices are rendered after the original article-paper appendix, in the order listed. Full mode compiles all registered/enabled appendices. Partial mode skips unselected appendix bodies and headings; main chapter headings and front matter remain, as previously. Legacy `A02` etc. are accepted; the GUI uses full appendix filename stems. Unlike V2, A01 and A08 can be omitted in partial mode. The extended-guide entry point still requires its original external PDFs.
- Optional config key example (inside `\ThesisSetup`, comma-separated from other keys):

```latex
appendices = {
  {A01ethics_clearance}{Student Research Ethics Clearance},
  {A09_test_results}{Test results}
},
include-only = {M06, A09_test_results}
```

## Academic catalog sources

- https://old.dlsu.edu.ph/administration/
- https://old.dlsu.edu.ph/offices/
- https://old.dlsu.edu.ph/colleges/cla/
- https://old.dlsu.edu.ph/colleges/cos/departments/
- https://old.dlsu.edu.ph/colleges/bagced/academic-departments/
- https://old.dlsu.edu.ph/colleges/gcoe/academic-departments/
- https://old.dlsu.edu.ph/tdsol/
- https://old.dlsu.edu.ph/soll/
- https://old.dlsu.edu.ph/admissions/undergraduate/degree-programs/
- https://old.dlsu.edu.ph/admissions/undergraduate/undergraduate-degree-codes/
- https://old.dlsu.edu.ph/admissions/graduate/degree-programs/
- Individual college undergraduate and graduate degree programs pages under https://old.dlsu.edu.ph/colleges/ (gcoe, ccs, cla, cos, rvrcob, bagced, soe).
- https://old.dlsu.edu.ph/colleges/gcoe/academic-departments/electronics-computer-engineering/undergraduate-programs-electronics-engineering/

## Verification

Tested in Linux using Tkinter under Xvfb: catalog selection, automatic abbreviation, date popup, today flag, conditional signatories, author limit, registering/removing appendices, save/reload. The legacy V2 full configuration generated a 125-page PDF on the first LaTeX pass. Custom appendix + M06 partial build completed all three LaTeX passes (33 pages). Full multi-pass build, Windows and GitHub runner not retested.
