# DLSU DECEE Thesis LaTeX Template

A LaTeX manuscript template for the **Department of Electronics, Computer, and Electrical Engineering (DECEE)** of the Gokongwei College of Engineering, De La Salle University – Manila. Based on the DLSUdtp format (2020.10.22), the repository supports Electronics Engineering (ECE), Computer Engineering (CpE), and Electrical Engineering (EES) through a graphical configurator and automated PDF compilation on GitHub.

## Quick start

1. Clone your group's repository and open the repository folder in Visual Studio, Visual Studio Code, or your preferred editor.
2. Launch the **Thesis Configurator** and enter your group's details. Select your PRO stage and click **Save configuration**.
3. Write your manuscript in the [M-prefixed files](#where-to-write-your-manuscript). Add figures, references, and appendices as needed.
4. Commit and push your changes to GitHub.
5. Open the repository's **Actions** tab, select the successful **Build LaTeX document** run, and download the manuscript artifact.

You normally do not need to edit `document.tex`, `00config.tex`, or any of the formatting modules directly.

## 1. Configure your thesis

### Launch the configurator

Install [Python 3.9 or later](https://www.python.org/downloads/) with Tcl/Tk (Tkinter) support. No third-party Python packages are required.

**Windows:** Double-click [Launch_Thesis_Configurator.bat](Launch_Thesis_Configurator.bat) in the repository root.

Alternatively, from the repository root in your terminal, run:

```sh
python thesis_configurator.py
```

On macOS or Linux, use `python3 thesis_configurator.py` if your Python installation uses the `python3` command. Tkinter must be available on your system.

### Fill out the four tabs

| Tab | What to configure |
| --- | --- |
| **Thesis details** | Engineering program, degree type, group ID, title, keywords, defense date, and document options. The college, department, degree name, abbreviation, and document type are determined automatically. |
| **Authors** | Add one to five authors. Enter each surname and given names/initials separately. |
| **Signatories** | Enter the adviser, panel chair, examiners, and other applicable signatories. The available fields depend on the degree and manuscript format. |
| **Build & Files** | Select the PRO stage, open chapter files, and configure the bibliography style, approval PDF, and appendices. |

For a ladderized program, select the graduate manuscript and approval format if appropriate to your submission. The original undergraduate title page uses the title as entered, in regular normal-sized text, and identifies the department. The graduate title page uses a large bold uppercase title and identifies the Graduate School. Both display the compilation date as Month Day, Year.

Use **Today (at compilation)** to use the date on which LaTeX compiles the manuscript, or choose a fixed defense date using the calendar.

If entering ordinary text containing LaTeX special characters such as `&`, `%`, or `_` in titles and names, enable **Treat edited titles and names as plain text (escape LaTeX symbols)** before saving. Leave it off if deliberately entering LaTeX commands. This setting does not modify chapter files.

Click **Save configuration** when done. The configurator updates [manuscript/00config.tex](DLSUdtp_out/_LaTeX/manuscript/00config.tex). Commit that file along with your manuscript changes. Use **Reload** if the configuration has changed on disk.

### Choose your PRO stage

The stage in **Build & Files** determines which main chapters appear and whether the manuscript is a proposal. The seven chapter buttons open their respective LaTeX source files in your system’s associated editor. Chapters not included in the selected stage are disabled and labeled **Unlocked at PRO2** or **Unlocked at PRO3**. Changing the stage updates the buttons immediately; save the configuration to apply the stage to the manuscript build. If a chapter does not open, associate .tex files with your preferred editor or open it directly in your repository.

| Chapter | PRO1 | PRO2 | PRO3 |
| --- | :---: | :---: | :---: |
| 1. Introduction | Yes | Yes | Yes |
| 2. Literature Review | Yes | Yes | Yes |
| 3. Theoretical Considerations | — | Yes | Yes |
| 4. Design Considerations | — | Yes | Yes |
| 5. Methodology | — | Yes | Yes |
| 6. Results and Discussions | — | — | Yes |
| 7. Conclusions, Recommendations, and Future Directives | — | — | Yes |
| Proposal | Yes | No | No |
| Finished Document | — | — | Optional |

The document is called a thesis (or a dissertation for PhD students). Only PRO1 is a proposal. PRO3 is the only stage that allows **Finished Document**; enable it when the manuscript is ready for the finished-document format. Switching away from PRO3 clears this setting. Front matter and bibliography are assembled separately; appendices are managed independently.

## 2. Where to write your manuscript

All editable manuscript content is in [`DLSUdtp_out/_LaTeX/manuscript/`](DLSUdtp_out/_LaTeX/manuscript/). Files beginning with `M` contain the main manuscript; files beginning with `A` contain appendices. The numbers in filenames indicate source order, not necessarily the printed chapter or appendix number.

### Preliminary sections

| File | Content |
| --- | --- |
| [M01abstract.tex](DLSUdtp_out/_LaTeX/manuscript/M01abstract.tex) | Abstract |
| [M02acknowledgment.tex](DLSUdtp_out/_LaTeX/manuscript/M02acknowledgment.tex) | Acknowledgment (when included by the document format) |
| [M03abbreviation.tex](DLSUdtp_out/_LaTeX/manuscript/M03abbreviation.tex) | Abbreviations and acronyms |
| [M04notation.tex](DLSUdtp_out/_LaTeX/manuscript/M04notation.tex) | Mathematical notations |
| [M05glossary.tex](DLSUdtp_out/_LaTeX/manuscript/M05glossary.tex) | Glossary |

### Main chapters

| File | Chapter | First included in |
| --- | --- | --- |
| [M06introduction.tex](DLSUdtp_out/_LaTeX/manuscript/M06introduction.tex) | 1. Introduction | PRO1 |
| [M07literature_review.tex](DLSUdtp_out/_LaTeX/manuscript/M07literature_review.tex) | 2. Literature Review | PRO1 |
| [M08theoretical_considerations.tex](DLSUdtp_out/_LaTeX/manuscript/M08theoretical_considerations.tex) | 3. Theoretical Considerations | PRO2 |
| [M09design_considerations.tex](DLSUdtp_out/_LaTeX/manuscript/M09design_considerations.tex) | 4. Design Considerations | PRO2 |
| [M10methodology.tex](DLSUdtp_out/_LaTeX/manuscript/M10methodology.tex) | 5. Methodology | PRO2 |
| [M11results_and_discussions.tex](DLSUdtp_out/_LaTeX/manuscript/M11results_and_discussions.tex) | 6. Results and Discussions | PRO3 |
| [M12conclusions.tex](DLSUdtp_out/_LaTeX/manuscript/M12conclusions.tex) | 7. Conclusions, Recommendations, and Future Directives | PRO3 |

### References and supporting files

| File or folder | Purpose |
| --- | --- |
| [M13references.bib](DLSUdtp_out/_LaTeX/manuscript/M13references.bib) | Bibliography entries in BibTeX format |
| [figure/](DLSUdtp_out/_LaTeX/figure/) | Figures, diagrams, signed approval sheets, and other image/PDF assets |
| [code/](DLSUdtp_out/_LaTeX/code/) | Source code or listings used in the manuscript |
| [reference/](DLSUdtp_out/_LaTeX/reference/) | Supporting reference files |
| [article_forum_paper.tex](DLSUdtp_out/_LaTeX/article_forum_paper.tex) | Separate research article source; compile separately to update its PDF |

Chapter headings are generated automatically. Write sections, subsections, paragraphs, equations, figures, and tables in the respective M files; do not add another `\chapter{...}` to M06–M12.

The supplied chapter files contain examples and writing instructions. Replace all placeholder text, sample figures, tables, and references with your own research. **Show writing guides** hides conditional guidance, but not all sample content or inline instructions are controlled by that option. Review the compiled PDF before submission.

## 3. Manage appendices

Use the **Appendices** section of **Build & Files** in the configurator.

- **Add existing .tex:** Register an A-prefixed `.tex` file already in `manuscript/`, such as `A09test_results.tex`.
- **Create appendix:** Enter a title. The configurator creates a new numbered `.tex` file in `manuscript/` and registers it when you save. Write the appendix body in that file; its heading is generated automatically.
- **Remove:** Unregister an appendix without deleting its source file.

For PRO1 and PRO2, select only the appendices needed. PRO3 includes all registered appendices, subject to the Publication list and Author biographies options. Remove unwanted registrations before building PRO3. Commit newly created appendix files together with the configuration.

The template comes with the following appendix files:

| File | Content |
| --- | --- |
| [A01ethics_clearance.tex](DLSUdtp_out/_LaTeX/manuscript/A01ethics_clearance.tex) | Student research ethics clearance |
| [A02answers_to_questions.tex](DLSUdtp_out/_LaTeX/manuscript/A02answers_to_questions.tex) | Answers to questions |
| [A03revisions_to_the_proposal.tex](DLSUdtp_out/_LaTeX/manuscript/A03revisions_to_the_proposal.tex) | Proposal revisions |
| [A04revisions_to_the_final.tex](DLSUdtp_out/_LaTeX/manuscript/A04revisions_to_the_final.tex) | Final revisions |
| [A05usage_examples.tex](DLSUdtp_out/_LaTeX/manuscript/A05usage_examples.tex) | LaTeX usage examples (reference material) |
| [A06publication.tex](DLSUdtp_out/_LaTeX/manuscript/A06publication.tex) | Publications and awards |
| [A07vita.tex](DLSUdtp_out/_LaTeX/manuscript/A07vita.tex) | Author biographies (Vita) |
| [A08article_papers.tex](DLSUdtp_out/_LaTeX/manuscript/A08article_papers.tex) | Article paper(s) |

**Author biographies:** Enabling this option allows the Vita appendix to appear when registered and selected for the build. The original Vita file uses the author names from the configuration but repeats the same sample biography and photograph for every author. Edit `A07vita.tex` to provide individual biographies and use your own photographs in `figure/`; the configurator does not yet edit these contents.

## 4. Add the signed approval sheet

Place your actual signed PDF inside [`DLSUdtp_out/_LaTeX/figure/`](DLSUdtp_out/_LaTeX/figure/). The default filenames are:

- Undergraduate: `Signed_Thesis_Approval_Sheet_Undergraduate.pdf`
- Graduate (including PhD): `Signed_Thesis_Approval_Sheet_Graduate.pdf`

You may replace the corresponding sample PDF or select a different PDF using **Browse…** in **Build & Files**. The file must be inside `_LaTeX/` so GitHub can access it after you commit and push. The configurator shows the appropriate path for the selected degree format.

For a signed approval sheet to appear, select PRO3, enable **Finished Document**, and enable **Include signed approval sheet**. The original formatting engine imports the first page of the selected PDF. Do not submit the sample approval or ethics-clearance documents in place of your actual records.

## 5. Compile and download the manuscript

### GitHub Actions (recommended)

1. Save the configuration and manuscript files.
2. Review the Git diff, then commit and push the changes, including any new figures, approval PDFs, bibliography entries, and appendices.
3. Go to the repository's **Actions** tab and open the workflow run for your latest commit.
4. Once the build succeeds, download **Download Manuscript Here (Rename to [Group ID]-[Thesis Title].pdf)** from the Artifacts section.
5. Extract `document.pdf` and rename it as required for submission.

The [workflow](.github/workflows/latex.yml) compiles `document.tex` with pdfLaTeX, processes BibTeX and the index when needed, and runs additional LaTeX passes. The configurator does not compile or push changes by itself. You do not need a local LaTeX installation to use the GitHub build.

### Local compilation (optional)

With a LaTeX distribution that provides pdfLaTeX, BibTeX, makeindex, and the required packages installed, run the following in a POSIX shell (e.g., Git Bash on Windows) from the repository root:

```sh
cd DLSUdtp_out/_LaTeX
pdflatex -file-line-error -halt-on-error -interaction=nonstopmode document.tex
sh format/finish_build.sh
```

The output is `DLSUdtp_out/_LaTeX/document.pdf`. Compile `document.tex`, not the individual chapter files.

## 6. Troubleshooting and advanced use

| Problem | What to check |
| --- | --- |
| Configurator does not open | Python and Tkinter are installed; `thesis_configurator.py` and `dlsu_academic_catalog.py` are in the repository root. |
| Wrong chapters appear | Select the correct PRO stage and save; commit the updated `00config.tex`. |
| Undefined configuration command | Ensure `document.tex`, `format/configuration.ltx`, and the configurator are from compatible revisions (V8 or later assembly engine for PRO presets). |
| Missing figures or appendices | Verify filenames, case, paths, and that the files were committed. |
| Unresolved references in a proposal | References to chapters excluded by the selected PRO stage may not resolve. Review cross-references before submission. |
| GitHub build fails | Open the failed compilation step and inspect the first fatal LaTeX or BibTeX error. |

Advanced users can edit `00config.tex` directly using the `\ThesisSetup{...}` key-value syntax. Commas separate settings, so enclose values containing commas in braces. Avoid conflicting manual `\includeonly` commands when using the PRO presets. The `format/` folder and `document.tex` are intended for template maintenance rather than routine writing.

The legacy extra-guides entry point requires six external PDFs not supplied in the original archive. Use the standard `document.tex` for regular manuscript builds. Supplied example PDFs are not regenerated until a build is run.

## About the template

This project adapts the DLSUdtp LaTeX format provided by the DLSU ECE faculty. See the original [README](DLSUdtp_out/_README.txt) and [changelog](DLSUdtp_out/_CHANGELOG.txt) for template background and formatting history.

The configurator and PRO-stage workflow simplify manuscript preparation; they do not independently certify compliance with current university submission requirements. Confirm the required sections, formatting, and signed documents with your adviser and department before final submission.
