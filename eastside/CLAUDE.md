# Eastside Petalocos app

Seth's second league, built as a copy of the Petalocos app (same template, maroon theme).
Live at https://sethnobmann.github.io/petalocos-live/eastside/app/

- Source lives in `eastside/` (app/template.html, scripts/, data/). Built files go to `docs/eastside/`.
- Yahoo league 340717 (2026, key 470.l.340717). Points total = league champ; H2H is a side pot
  using Yahoo's weeks 1-14 matchups (`data/h2h_schedule.csv`), then the same top-6 bracket as Petalocos (weeks 15-17).
- End of season works like Petalocos (points run through week 18, then `data/history/final_<year>.json`): see ../CLAUDE.md.
- History 2007-2025 in `data/history/` came from Yahoo's API (pub-api-ro.fantasysports.yahoo.com with Seth's
  Chrome cookies). H2H champs on file: 2013-2017 (Rob's board posts + Yahoo scores) and 2025.
- Build: `cd eastside && python3 scripts/h2h.py && python3 scripts/build_app.py && python3 scripts/build_preview.py`
- Live scores: `eastside/scripts/scrape_live.py` runs on the Mac mini from its own clone of this repo
  (launchd), same as the Petalocos scraper. It drives its own Chrome tab on /f1/340717.
- Push to main only after Seth says so.
