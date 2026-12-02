# Repository Guidelines

## Project Structure & Content

This repository is a French alternate-history atlas. The source of truth is
`scenarios_par_classe/`: each numbered class directory contains numbered
scenario directories, each with a required `fiche.yaml`. A developed entry may
also contain `scenario.md` (or the supported legacy names
`scenario-complet.md` and `developpement.md`). Numbered variants named
`scenario-<n>.md` are also supported and rendered as separate tabs. A scenario
directory may contain `sources.md` for its bibliography, and a `video-intro.webm`
(or `.mp4`) that plays over its jacket before revealing it. Illustrative images
live in `vignettes/`, with a `vignettes.yaml` manifest declaring each filename,
caption and chapter title; its contract is `schemas/vignettes.schema.json`.
The generator places each image at the end of its chapter and publishes a WebP.

`uchronies-generer` reads that content and produces the static site: an
editorial home page (`index.html`), one page per scenario
(`scenarios/<numero>.html` — les anciennes adresses listées dans
`redirections-scenarios.yaml` y redirigent), one per editorial parcours or structural
motif (`parcours/<id>.html`), and `atelier.html`, linked from every page. Les
anciennes URL de collections peuvent être conservées comme redirections vers un
parcours. There is
a single output: the production tools ship with the site. Each fiche's
collapsed "Coulisses" panel carries the two production prompts, generated for
that fiche — one to write its `scenario.md`, one to build the fiche and
everything around it — plus, for a developed scenario, a revision prompt to
bring its text and dossier to publication quality. The Atelier is the filterable
index that leads to them, reusing the catalogue's search, facet chips and live counter. Its default output, `site_uchronies/`, and the CI output,
`public/`, are generated files; do not edit them by hand. `uchronies-renumeroter` renames scenario directories
and rewrites their metadata after a numbering change. `uchronies-developper`
draws an eligible premise, runs the same two production prompts through a
command-line agent, commits and pushes each step as soon as it ends — the first
one already opens the merge request as a GitLab draft — and lifts the draft with
the final push. The
original working material is in `uchronies_classees_discussion.md`.
`atelier/` is a local, verifiable extraction workshop meant for a self-hosted
model served by vLLM; see `atelier/README.md`. It keeps its own `pyproject.toml`
and tests, so it can be installed alone on the Spark with a single mandatory
dependency, but the repository's development install declares it too: one
`pip install -e ".[dev]"` provides the `atelier` package and command, and its
tests run from `atelier/`. The optional `atelier` extra adds PDF reading.

## Build, Test, and Development Commands

Use Python 3. Install the development tools once before running the commands.

```powershell
python -m pip install -e ".[dev]"                       # install local tooling (atelier included)
pre-commit install                                      # local gate: portable paths, ruff and fiche validation
uchronies-verifier                                      # validate every fiche.yaml
uchronies-verifier --lieux-manquants                    # list the fiches still lacking lieux_divergence
uchronies-generer                                       # generate site_uchronies/index.html
uchronies-generer --sortie public                       # reproduce the CI build
ruff check .; ruff format --check .; python -m pytest   # CI quality checks
uchronies-renumeroter                                   # preview a renumbering
uchronies-renumeroter --appliquer                       # apply a renumbering
(cd atelier && python -m pytest)                        # the atelier's own tests
uchronies-developper --dry-run                          # preview the drawn premise
uchronies-developper                                    # develop it and open its MR
```

Two gates already cover a change, so do not rerun them by hand. The
pre-commit hooks reject Windows-incompatible paths, then run ruff and
`uchronies-verifier` on the whole corpus at commit time, which is why a fiche
cannot be committed invalid. The CI then
runs ruff, pytest on 3.11 and 3.13, `uchronies-verifier` and the
`--sortie public` build on every merge request — plus the atelier's own tests
when the change touches them — and the project refuses a merge on a red
pipeline.

`revue-code` adds an LLM code review to every merge request that touches code
(`src/`, `atelier/`, `tools/`, `tests/`, `scripts/`, `schemas/` and the CI
configuration). OpenCodeReview (`ocr`) reads the diff and posts inline
discussions with a summary note; `scripts/revue_mr.py` is its vendored GitLab
posting script. The job only fails on a `critical` finding. Its endpoint lives
in the project's CI/CD variables (`OCR_LLM_URL`); `.gitlab-ci.yml` holds the
model and the review settings. OCR does not read Markdown, so a merge request
that only touches fiches or scenarios is not reviewed.

The commands above are for the two cases the gates do not cover: reproducing a
failure the pipeline reported, and judging a change to the rendering. For the
second one, generate the site and open the affected page — the CI only checks
that `index.html` is non-empty, never what it looks like. Run the renumbering
script only when an intentional repository-wide renumbering is needed, since
it renames many directories.

## Fiches (`fiche.yaml`)

Each scenario lives in `scenarios_par_classe/<classe>/<numéro> - <titre>/` and
contains a `fiche.yaml` in schema version 2. Required top-level fields are
`schema_version`, `numero`, `slug`, `titre`, `resume`, `date_divergence`,
`precision_date`, `source_idee`, `publication`, `classement`, and `relations`.
The parser uses `yaml.safe_load`, so nested mappings and block prose are supported.
A fiche is written in block YAML and starts with `schema_version:`; the verifier
refuses a fiche serialized as JSON or as an inline mapping.

```yaml
schema_version: 2
numero: "16-35"
slug: "une-divergence-plausible"
titre: "Une divergence plausible"
resume: >-
  Une prémisse brève et précise.
date_divergence: "2026"
precision_date: annee
source_idee: {type: originale, auteur: moi}
publication: {format: premisse, statut: a_developper, niveau_editorial: atelier}
classement: {classe: XVI}
relations: {variantes: [], scenarios_apparentes: []}
```

`date_divergence` accepts a year or an ISO date (`1789`, `1914-07-31`,
`-0052`). Set `precision_date` to `annee`, `mois`, or `jour` accordingly.
For an inspiration, use `oeuvre` and, when known, the controlled `support`
(`bande_dessinee`, `film`, `jeu_de_role`, `jeu_video`, `livre`, `magazine`,
`serie_television`, or `chaine_youtube`). Use `auteur` for a named person.

`lieux_divergence` is an optional YAML list. Each element must have exactly
`nom`, `latitude`, and `longitude`; the coordinates are decimal numbers, with
latitude between -90 and 90 and longitude between -180 and 180. Use one or a
few representative places, without inventing excessive precision for a
widespread event.

```yaml
lieux_divergence:
  - nom: "Paris, France"
    latitude: 48.8566
    longitude: 2.3522
  - nom: "Versailles, France"
    latitude: 48.8049
    longitude: 2.1204
```

`publication.niveau_editorial` drives the whole interface: `canon` fiches open
the home page (the `mise_en_avant` one becomes the featured card),
`bibliotheque` fiches marked `mise_en_avant` fill the strip next to it, and
`atelier` fiches stay in the catalogue and on the Atelier page. Promoting a
fiche to `bibliotheque` or `canon` requires an `editorial` block with
`question_centrale`, `singularite`, and `motifs`. Motifs are the corpus's free
tag axis — unlike the closed vocabularies (`plausibilite`, `echelle`,
`dominantes`, `tonalites`), they are declared in `motifs.yaml` with their
displayed title and question. They are tags, not collections: a motif used by
a fiche but missing from that file fails both the verifier and the build. A
fiche's related scenarios are derived from the motifs it already
shares, so nothing has to be copied into both fiches;
`relations.scenarios_apparentes` stays available for a link no motif expresses,
and is then reciprocal. A weak fiche keeps its place with
`statut: a_revoir` plus a `revision` block whose `categorie` (`format` or
`developpement`) selects its Atelier diagnostic column.

The reference contract is [schemas/fiche.schema.json](schemas/fiche.schema.json);
[README.md](README.md#référence-du-schéma-v2) describes every field and closed
vocabulary in French, and a test fails when the two drift apart.
Each documented character lives in `personnages/<slug>/fiche.yaml`, with an
optional `notice.md` and an optional `portrait.png`/`.jpg`/`.webp` the generator
republishes as WebP; one directory per character is what keeps parallel
branches from colliding on a shared referential. A fiche cites them by slug in
`entites.personnages`, and keeps one-off walk-ons as plain names in
`entites.personnages_libres`; a plain name cited by two scenarios fails the
verifier and must become a character sheet. The site only publishes a page for
a real person, for a fictive character declared as an incarnation, or for a
fictive character carried by at least two scenarios: every other sheet keeps
its directory but gets no page, and the scenario citing it shows its name in
plain text. The contract is
[schemas/personnage.schema.json](schemas/personnage.schema.json).
Each documented organisation or cited place lives in `entites/<slug>/fiche.yaml`,
with an optional `notice.md`; a fiche cites it by slug in `entites.organisations`
or `entites.lieux`. The corresponding `*_libres` lists are reserved for an entity
unique to one scenario, and a recurring plain name must become an entity sheet.
The generator publishes every entity sheet as `entites/<slug>.html` and in
`entites.html`.
The contract is [schemas/entite.schema.json](schemas/entite.schema.json).

Motifs live in `motifs.yaml` and stay semantic tags. Editorial paths live in
`parcours/<id>/fiche.yaml`, with an optional `tronc-commun.md` for shared
chronology or context that is not itself a scenario: a `cycle` orders its members with hierarchical
numbers and gives each one a `principal`, `parallele`, or `spin_off` relation;
the latter two declare `rattache_a`. A `miroir` puts two or more scenarios in
regard and replaces the former diptyque/constellation distinction. Its members
have no number. `relations.variantes` is directional: a variant points to its canonical scenario;
`relations.scenarios_apparentes` is reciprocal and must be declared by both fiches.

## Skills du dépôt

Pour habiller ou remettre à niveau un scénario, ou pour créer ou réviser des
illustrations, lire le skill correspondant avant d'agir :

- [habillage-uchronies](skills/habillage-uchronies/SKILL.md) : concevoir la
  fiche, les entités, les relations, les sources et la jaquette autour d'un
  scénario déjà rédigé, sans toucher au récit ;
- [revision-editoriale-uchronies](skills/revision-editoriale-uchronies/SKILL.md) :
  diagnostiquer et réécrire un scénario existant, puis harmoniser son dossier
  jusqu'au niveau publiable ;

- [couvertures-uchronies](skills/couvertures-uchronies/SKILL.md) : une couverture
  de motif structurant, de cycle ou de miroir ;
- [illustrations-uchronies](skills/illustrations-uchronies/SKILL.md) : trois scènes
  distinctes tirées du récit complet d'un scénario.

Ces skills retrouvent leurs cibles dans les sources locales par nom, slug ou
numéro de scénario, sans demander d'URL. Les motifs et parcours n'ont pas de
numéro global : un numéro de scénario sert à retrouver les ensembles auxquels
il appartient, avec clarification si plusieurs conviennent. Les illustrations
de scénario s'intègrent par leur manifeste `vignettes/vignettes.yaml`.

## Content, Style, and Naming

Keep prose and user-facing metadata in French. Name a new directory
`<numero> - <Titre>`; for example, `16-35 - Une divergence plausible`. Keep
scenario Markdown within the renderer's supported subset: headings (`#` to
`###`), paragraphs, `-` or `*` lists, blockquotes, horizontal rules, emphasis,
HTTP(S) Markdown links, and fenced code blocks — no tables, no `####`, no HTML.

A developed `scenario.md` follows the corpus plan: `# <titre>` identical to the
fiche title, a `##` preamble (`## Prologue — …` or `## Principe général`),
`# I. Le point de divergence — …`, roman-numbered chronological chapters,
`# État final — <date précise>`, and `# Conclusion — Ce que la France a gagné,
perdu et déformé`. Chapters must be `#`: only the `#` headings after the
leading title, and the `##` ones preceding them, feed the page's table of
contents.

For Python, follow the existing four-space indentation, type hints, declared
runtime dependencies, and French identifiers/messages.

## Media Policy

Images and videos are committed as sources: a scenario's `jaquette.png` at
1024 × 1536, a character's `portrait.*`, a parcours' `couverture.*`, a
`video-intro.webm`. The generator derives every published WebP, so derived
files are never committed. When a scenario already contains a
`jaquette-prompt.md`, preserve it unchanged: do not edit, replace, or regenerate
it. A scenario's `vignettes/` holds the final illustrative images and their
`vignettes.yaml` manifest, never intermediate renders.
Every replaced version of a binary stays in the
history forever: as of October 2026 the repository history holds 2.8 GiB of
PNG for 0.55 GiB of current PNG. Commit a visual once it is final, do not
regenerate one in place without an editorial reason, and keep benchmark
outputs, intermediate renders and comparison sheets out of the repository
(`tools/jaquettes/banc-essai/` is ignored for that reason). Prefer
`git clone --filter=blob:none`; on gitlab.com runners the full fetch that
`build-public` needs for publication dates costs about three seconds, so CI
does not need a partial clone.

## Testing Guidelines

`tests/test_generer_site.py` holds the generator's unit tests and
`tests/test_developper.py` those of the premise automation (`python -m pytest`).
Write or adjust the tests a change needs; the CI runs them on both supported
Python versions for every merge request, so let the pipeline report rather than
running the suite locally as a routine step. Changes to parsers or rendering
should be covered against entries with and without `scenario.md`, and a
rendering change still deserves a look at the generated page.

## Commits & Pull Requests

Recent history uses short, imperative French subjects such as `Ajoute le
scénario Jean Moulin survivant`; English is also present for structural work.
Keep commits focused and describe the user-visible content or behavior. Pull
requests should summarize changed scenarios or generator behavior, link any
relevant issue, and include a screenshot when changing generated site UI.
