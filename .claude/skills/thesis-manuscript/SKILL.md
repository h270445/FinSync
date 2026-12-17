---
name: thesis-manuscript
description: Use when working on the Hungarian FinSync thesis manuscript (Word), for example the December skeleton, a chapter draft, the Feladatkiírás or the Tartalmi összefoglaló. Drafts Hungarian text from the repository's evidence for the author to rewrite, in the SZTE format, with every claim and number traced to a commit, test or result file.
---

# Thesis manuscript

- Version: 1.3 (2026-12-17)
- Owner: Bence Varga
- Why it exists: the BSc thesis is written in Hungarian in Word, from the English evidence in `docs/` (the [thesis map](../../../docs/thesis-map.md)). The supervisor asked for the skeleton of the first chapters in December (2026-11-16). The author decided on 2026-11-24: Word as the tool; Claude Code writes Hungarian draft text and the author rewrites and checks it, which chapter 9 says openly; the December skeleton is the Bevezetés and chapters 1–3. Without fixed rules a draft could carry numbers from memory, invented sources or terms that differ from the UI.

## Input

- The chapter or part to work on, and the current manuscript: the author's Word file in the project files, `/mnt/project-files/thesis/` (never in the repository: it is a binary and holds the author's personal motivation).
- The evidence the [thesis map](../../../docs/thesis-map.md) lists for that chapter, and the [terminology](terminology.md).
- The format the author observed in a sample SZTE thesis (summarised below; the sample itself is another student's work and is never copied or stored).

## Output

1. A Hungarian draft as a separate Word file in `/mnt/project-files/thesis/` (`fejezet-<n>-tervezet-v<k>.docx`, or `FinSync-szakdolgozat-vaz-v<k>.docx` for the skeleton), built with the generator in `/mnt/project-files/thesis/tools/` (docx-js, available in the agent's environment; not a repository dependency). Each drafted part starts with a grey note "MI-tervezet, a szerző átírja", which the author deletes when the part is rewritten.
2. Next to each paragraph group, a grey "Repó:" note naming the evidence (file, test, result file, commit), so the author can check and cite it.
3. In the repository: the thesis map row of the chapter updated ("draft v<k> delivered on ..."), an `ai-usage.md` log row (what was drafted, how it was checked) and, when the author states one, the author decision.
4. `python .claude/skills/thesis-manuscript/check_manuscript.py <file.docx>` prints OK on every delivered file (layout, part order, summary labels, captions, reference format and citations, avoided words of the terminology); before submission the author runs it with `--final`, which also refuses placeholders, AI-draft markers, "Repó:" notes, tracked changes and a missing commit id.
5. A short report: what was drafted, the open `[KITÖLTENDŐ]` and `[ELLENŐRIZENDŐ]` points, and questions for the author.

## Format (Informatikai Intézet rules, checked 2026-12-14)

The binding rules are the institute's thesis regulation ([Diplomamunka, szakdolgozat szabályzat](https://www.inf.u-szeged.hu/hallgatoknak/diplomamunka-szakdolgozat), accepted 2019-11-14) and its annexes: [2. structure and format](https://www.inf.u-szeged.hu/hallgatoknak/diplomamunka-szakdolgozat/szerkezeti-es-formai-kovetelmenyek), [3. evaluation criteria](https://www.inf.u-szeged.hu/hallgatoknak/diplomamunka-szakdolgozat/a-dolgozat-elbiralasi-szempontjai). They replace what was first taken from the sample thesis where the two differ. AI use: the [SZTE student guide](https://u-szeged.hu/oktig/mesterseges/mi-tmutato-szte-hallgato) asks that the thesis state which tool was used, where and for what (in the introduction or a footnote); the supervisor's own rule comes first.

- **Length:** 25–50 pages on BSc, without the appendices; the summary, contents, main part and references count.
- **Content (gazdaságinformatikus BSc):** known algorithms implemented, tested and analysed on an economic task, with examples of the economic benefit and the limits of applicability.
- **Layout:** A4 portrait, Times New Roman 12 pt, justified, 1.5 line spacing; 2.5 cm margins with about 1 cm binding margin; Heading 1 14 pt bold, other headings 12 pt bold, an empty line before and after; headings numbered in Arabic numerals, contents at most three levels; a new paragraph indented without an empty line, except right after a heading; page numbers bottom right from page 2; printed single-sided.
- **Order:** title page, Feladatkiírás (from the supervisor), Tartalmi összefoglaló (at most one page: topic, task, method, tools, results, 4–6 keywords; the fixed subheadings A téma megnevezése, A megadott feladat megfogalmazása, A megoldási mód, Alkalmazott eszközök, módszerek, Elért eredmények, Kulcsszavak), Tartalomjegyzék, main part (Bevezetés and the chapters), Irodalomjegyzék, Nyilatkozat (the institute's text; uploading accepts it, signing is optional), Köszönetnyilvánítás (optional), Mellékletek (optional), Elektronikus melléklet. No compulsory part may be empty.
- **Electronic appendix:** the PDF, and the source code and other material in one zip of at most 5 MB on CooSpace; what does not fit stays reachable (the repository) until the end of the exam period; the text names the GitHub repository, the branch, the release tag and the full commit hash.
- **Evaluation (100 points):** results 20, effort and independence 20, correctness 20, nature of the solution 15, structure, style and presentation 15, literature 10.
- Figures numbered per chapter ("3.1. ábra"), with a caption under each; tables likewise ("3.1. táblázat").
- References: a numbered list in 10 pt with an empty line between entries, cited as [n] in the text; a web source with its author where there is one, its title, URL and "Utolsó megtekintés: ÉÉÉÉ. HH. NN.". A quotation is marked and cited; unmarked copying is plagiarism.
- The author's details: Varga Bence, gazdaságinformatikus BSc, nappali tagozat (TTIK); supervisor Dr. Bilicki Vilmos, egyetemi docens (the position the supervisor asked for on the title page on 2026-12-17).
- The working outline: Bevezetés; 1. A probléma és a meglévő megoldások; 2. Követelmények, szerepkörök és használati esetek; 3. Architektúra és technológiák; 4. Tranzakció-egyeztetés; 5. Hibrid kategorizálás és nyelvi modell; 6. Biztonság és adatvédelem; 7. Kliensek és adatforrások; 8. Tesztelés és kiértékelés (with the known limits as its last section); 9. MI-támogatott fejlesztési módszertan (endpoint-and-screen-checklist and dev-test-evaluation in depth, author's choice of 2026-11-24); 10. Összefoglalás, the compulsory closing chapter with three sections: Összefoglalás, Tapasztalatok, Továbbfejlesztési lehetőségek (supervisor, 2026-12-01).

## Prohibitions

- **Never copy text, sentences or distinctive wording from the sample thesis or any other thesis**, and never store the sample or an extract of it in the repository or in an output file. Only the format conventions above are taken from it.
- **Never put a number in the draft that is not in a result file, a test output of this session or a linked document**; numbers are copied, not recalled. A number that cannot be traced is left as `[ELLENŐRIZENDŐ]`.
- **Never invent a source.** A reference enters the Irodalomjegyzék only after the page was opened in this session, with the date; otherwise the claim is marked `[FORRÁS ELLENŐRIZENDŐ]`.
- Never overwrite the author's edited manuscript. Drafts are new files; a change to the author's file is made only when asked, and then as tracked changes.
- Never write in the author's name what the author did not do or decide, and never present AI-drafted text as written by the author: the drafts carry their marker until the author rewrites them, and chapter 9 describes the method. The Nyilatkozat and the Köszönetnyilvánítás are the author's own.
- Never put the author's personal motivation (family finances, workplace), another person's data, an e-mail address or a token in the repository; they belong only in the Word files in the project files. The Bevezetés asks the author how much of the family background is to appear in the public thesis.
- Never put the Feladatkiírás draft forward as final: the supervisor issues it; the draft is marked "TERVEZET".
- Never use a term that differs from the UI or the [terminology](terminology.md) for the same thing; a new term is added to the terminology first.
- Never name a model identifier except where the result files do (the measured categorizer in chapter 8).

## Steps

1. **Scope.** Which part, which version of the manuscript, which evidence (thesis map row). Read the evidence files, not summaries of them.
2. **Outline first.** For a new chapter: section headings with one line each and the evidence per section. The author confirms the outline before the prose (checkpoint 1).
3. **Draft.** Hungarian, plain academic register, first person plural avoided where the sample's practice is impersonal; short paragraphs; terms from the terminology; each claim with its "Repó:" note; figures from the design views rendered to PNG (Mermaid, the render step of the [docs-and-comments](../docs-and-comments/SKILL.md) skill) and numbered per chapter. The design views are labelled in English, so a figure for the manuscript is a Hungarian-labelled copy of the view (same nodes and arrows, terms from the terminology), kept with its PNG in `/mnt/project-files/thesis/abrak-v<k>/` (sources in `forras/`), never in the repository; the "Repó:" note names the view it was copied from.
4. **Build, check and look.** Run the generator, then `check_manuscript.py` on the file (OK required), convert the file to PDF and look at the pages (headers, page numbers, headings, captions); fix and rebuild.
5. **Log.** Thesis map row, `ai-usage.md` log row ("Hungarian draft of chapter N, checked against ..."), time log through the [session-wrap-up](../session-wrap-up/SKILL.md) skill.

## Self-check

- Every number in the draft appears in a linked result file or a command output of the session.
- Every reference has a URL or bibliographic data and a "last opened" date from this session.
- No paragraph without a "Repó:" note in a chapter about the system.
- `grep` of the repository diff finds no Hungarian sentence of the Word draft (the drafts stay in the project files).
- The terms of the draft are in the terminology, and `check_manuscript.py` prints OK.

## Human checkpoints

1. **Before** the prose of a chapter: the author confirms the outline.
2. **Before** the family background or any personal detail appears in a draft: the author says how much of it goes into the public thesis.
3. **After**: the author rewrites the draft in Word; the AI marker is removed only by the author.

## Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-11-24 | First version, from the sample SZTE thesis the author provided (format only) and the author's decisions of 2026-11-24: Word, AI drafts that the author rewrites, the December skeleton of the Bevezetés and chapters 1–3. The checker `check_manuscript.py` (standard library only) taken from the parallel Remote Control draft at the author's choice, reading the Avoid column of the terminology. |
| 1.1 | 2026-12-04 | Skeleton v0.2 (Bevezetés and chapters 1–3 drafted): the working outline ends with the compulsory closing chapter (Összefoglalás, Tapasztalatok, Továbbfejlesztési lehetőségek, supervisor 2026-12-01) and the known limits move to the end of chapter 8; figures are Hungarian-labelled copies of the design views, kept in the project files. |
| 1.2 | 2026-12-14 | The format section rewritten from the Informatikai Intézet's official rules (length 25–50 pages, headings 14/12 pt, indented paragraphs, page numbers bottom right from page 2, binding margin, references 10 pt, electronic appendix last, evaluation criteria, the gazdaságinformatikus content requirement) and the SZTE student guide on AI use, after the author found no separate information on the minimum length. |
| 1.3 | 2026-12-17 | The supervisor's position on the title page is "egyetemi docens" (supervisor, 2026-12-17). |
