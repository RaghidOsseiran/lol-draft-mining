# lol-draft-mining

> _TODO: one-line project description._

## Setup

Requires Python >= 3.11. Tested on macOS with zsh.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # exact pinned versions
pip install -e . --no-deps        # installs lol_draft + the lol-crawl command
```

For Jupyter, install the optional `dev` extra instead of the last line (the quotes are needed in zsh):

```bash
pip install -e ".[dev]"
```

## Reproduce the data

The crawler pulls one year of pro drafts from Leaguepedia's Cargo API. It takes about 5–10 minutes and is rate-limited, so run it once:

```bash
lol-crawl <year> data/raw/drafts_<year>.csv   # e.g. lol-crawl 2026 data/raw/drafts_2026.csv
```

`data/raw/` is the crawler's immutable output: it is never edited by hand. Cleaning writes to `data/interim/` and `data/processed/`.

## Project structure

The layout is a lighter version of [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/).

```text
.
├── data/
│   ├── raw/            # immutable crawler output
│   ├── interim/        # intermediate cleaned data
│   └── processed/      # final datasets for analysis
├── docs/
│   └── decisions.md    # design decision log
├── lol_draft/
│   ├── dataset.py      # Leaguepedia crawler (lol-crawl)
│   └── clean.py        # cleaning
├── notebooks/          # exploration and analysis
├── reports/
│   └── figures/        # generated figures
├── pyproject.toml      # package metadata, loose dependency bounds
└── requirements.txt    # pinned versions for reproducibility
```

## Design decisions

See [docs/decisions.md](docs/decisions.md).

## Credits

- Match and draft data: [Leaguepedia](https://lol.fandom.com/), licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- Project layout adapted from [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/) (DrivenData).

lol-draft-mining isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.