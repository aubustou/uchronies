# Repository Guidelines

## Project Structure & Content

This repository is a French alternate-history atlas. The source of truth is
`scenarios_par_classe/`: each numbered class directory contains numbered
scenario directories, each with a required `fiche.yaml`. A developed entry may
also contain `scenario.md` (or the supported legacy names
`scenario-complet.md` and `developpement.md`). Numbered variants named
`scenario-<n>.md` are also supported and rendered as separate tabs. A scenario
directory may contain `sources.md` for its bibliography.

`generer_site.py` reads that content and produces the static site. Its default
output, `site_uchronies/`, and the CI output, `public/`, are generated files;
do not edit them by hand. `renumerer_uchronies.py` renames scenario directories
and rewrites their metadata after a numbering change. The original working
material is in `uchronies_classees_discussion.md`.

## Build, Test, and Development Commands

Use Python 3; the scripts intentionally have no external dependencies.

```powershell
python generer_site.py                 # generate site_uchronies/index.html
python generer_site.py --sortie public # reproduce the CI build
python -m py_compile generer_site.py   # syntax check used by CI
python renumerer_uchronies.py          # renumber and rename all entries
```

Open the generated `index.html` in a browser to smoke-test navigation, search,
and scenario pages. Run the renumbering script only when an intentional
repository-wide renumbering is needed, since it renames many directories.

## Content, Style, and Naming

Keep prose and user-facing metadata in French. Name a new directory
`<numero> - <Titre>`; for example, `615 - Une divergence plausible`. Keep its
`fiche.yaml` with these four required JSON-quoted YAML strings:

```yaml
numero: "615"
titre: "Une divergence plausible"
resume: "Une prémisse brève et précise."
date_divergence: "2026"
```

The optional JSON-quoted strings `source_idee` (default: `moi`) and
`premisse_complete` are supported and used by the generated site. Keep
scenario Markdown within the renderer's supported subset: headings (`#` to
`###`), paragraphs, `-` or `*` lists, blockquotes, horizontal rules, emphasis,
HTTP(S) Markdown links, and fenced code blocks.

For Python, follow the existing four-space indentation, type hints, standard
library-only approach, and French identifiers/messages.

## Testing Guidelines

There is no dedicated test suite or coverage target. Before submitting changes,
run the syntax check and generate to `public/`; confirm `public/index.html` is
non-empty and inspect the affected scenario in a browser. Changes to parsers or
rendering should be checked against entries with and without `scenario.md`.

## Commits & Pull Requests

Recent history uses short, imperative French subjects such as `Ajoute le
scénario Jean Moulin survivant`; English is also present for structural work.
Keep commits focused and describe the user-visible content or behavior. Pull
requests should summarize changed scenarios or generator behavior, link any
relevant issue, and include a screenshot when changing generated site UI.
