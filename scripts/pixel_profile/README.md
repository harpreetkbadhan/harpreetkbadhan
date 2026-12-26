# Pixel profile

Draws the animated cards in the profile README. Python standard library only.

| I want to | Do this |
|---|---|
| Change text, projects, clients or stack | Edit `config.py` |
| Change colours or speed | Edit the top of `svg.py` (`CYCLE` is the loop in seconds) |
| Add a merged PR or a project | Edit `UPSTREAM` or `PROJECTS` in `config.py`, then run `PYTHONPATH=scripts python3 -m pixel_profile.readme` |
| Build locally | `GITHUB_TOKEN=$(gh auth token) PYTHONPATH=scripts python3 -m pixel_profile.build --out dist` |
| Run the tests | `PYTHONPATH=scripts python3 -m unittest discover -s tests -t .` |
| Use a new photo | `tools/make_portrait.py photo.png` (needs Pillow, plain blue backdrop) |

The daily workflow publishes to the `cards` branch. If GitHub cannot be read, nothing is published and the old cards stay.
JetBrains Mono is embedded under the SIL Open Font License, see `fonts/OFL.txt`.
