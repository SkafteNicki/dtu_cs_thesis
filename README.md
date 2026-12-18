# How to write a DTU Compute thesis

This repository contains the documentation on how to write a thesis at DTU Compute. The documentation is created by
[Nicki Skafte Detlefsen](https://skaftenicki.github.io/) and mostly based on his experiences from supervising students
writing their thesis at DTU Compute. It is built using [Zensical](https://zensical.org/). The documentation is hosted on
[GitHub Pages](https://pages.github.com/). To build the documentation locally, follow the instructions below.

```
# Clone the repository
git clone https://github.com/SkafteNicki/dtu_cs_thesis
cd dtu_cs_thesis
# either install with pip
pip install pyproject.toml
zensical serve
# or install and run with uv
uv sync
uv run zensical serve
```

Common commands are collected in the `justfile`. With [just](https://just.systems/) installed, run `just` to list them, for
example `just docs` to serve the documentation.

Documentation is online here: <https://skaftenicki.github.io/dtu_cs_thesis/>

## Adding a page

1. Create `docs/my_page.md`. Start it with a short header; the page title comes from the next step.

    ```markdown
    ---
    description: One sentence, shown on the front page and in search results.
    stage: body
    ---
    ```

    `stage` colours the small fish that shows where in the project the page belongs. Use `before`, `head`, `body`, `tail`
    or `after`, a list such as `[body, tail]`, or leave it out for reference pages.

2. Add the page to `nav` in `mkdocs.yaml`. It then shows up in the menu and in the chapter list on the front page.

Any `- [ ]` list in a page becomes a checklist that remembers what the reader ticked.

## Changing the design

| What                                                  | Where                                                |
|-------------------------------------------------------|------------------------------------------------------|
| Colours, fonts and spacing                            | `docs/stylesheets/extra.css`, variables at the top   |
| Front page layout                                     | `overrides/home.html`                                |
| Date planner, markup                                  | `overrides/partials/planner.html`                    |
| Date planner, rules for project length and deadlines  | `docs/javascripts/site.js`, "Rules" section          |
| Small fish on each page                               | `overrides/partials/minifish.html`                   |
| Plots (run `uv run scripts/figures.py all`)           | `scripts/figures.py`                                 |

Everything else comes from Zensical's own theme, so `uv lock --upgrade-package zensical` keeps working.

## Checking links

CI checks all links with [lychee](https://lychee.cli.rs) on every pull request and once a week. It checks the built
site, so `#anchor` links are resolved exactly as readers see them, plus this README and the Markdown in the cookiecutter
template. Settings and the list of excluded sites (with the reason for each) are in `lychee.toml`. To run the same check
locally, [install lychee](https://lychee.cli.rs/guides/getting-started/) and run from the repository root:

```
uv run zensical build --clean
lychee site README.md '{{ cookiecutter.project_name }}/**/*.md'
```
