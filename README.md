# news-image-20261127

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-ff2d78)](https://make.fun/bounty/news-image-20261127)
[![GitHub last commit](https://img.shields.io/github/last-commit/fengchige/news-image-20261127)](https://github.com/fengchige/news-image-20261127/commits/main)
[![GitHub license](https://img.shields.io/github/license/fengchige/news-image-20261127)](https://github.com/fengchige/news-image-20261127/blob/main/LICENSE)

Sum up 27 November 2026's world news in one image, for the [make.fun bounty news-image-20261127](https://make.fun/bounty/news-image-20261127). `main.py` draws a newspaper-style infographic of the day: 37 dated stories from Friday 27 November 2026, across 11 regions and 19 fields, with the three lead stories, a day-in-numbers strip, stories 4-13, a list of 24 more stories, and a date check that keeps out stories from other days.

## Run

```sh
python3 main.py
```

The program writes exactly one file, `output.png` (1600 x 1480), into the directory named by `MAKEFUN_OUTPUT_DIR`, or into `./output` when that variable is unset. It uses only the Python standard library: no network, no third-party packages, no system fonts, no clock and no randomness, so it runs in the grader's read-only, no-network sandbox and exits 0.

## How it was built

`main.py` was revised across three separate rounds, each in its own commit (see `session.json` for the record):

1. Drawing engine, PNG writer, header, the three lead stories and the day-in-numbers strip.
2. Taller canvas and a two-row grid with stories 4-13.
3. Final section with stories 14-37, a date check and a note on how sure each claim is.

## License

MIT. See [LICENSE](LICENSE).
