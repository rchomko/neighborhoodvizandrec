# Neighborhood Matcher

Pick a Chicago neighborhood you like, and this app finds the parts of Washington, D.C. that feel most like it. It compares the mix of places in each neighborhood, such as cafes, parks and bookstores, across 98 Chicago and 34 D.C. neighborhoods.

![Wicker Park matched with U Street Corridor, Adams Morgan and Georgetown](docs/screenshot.png)

## Run it

You need Python 3.11+ and Node 22. There are no API keys or databases to set up.

```bash
pip install -r requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
python -m backend.app          # then open http://localhost:5000
```

On a Mac, AirPlay may already be using port 5000. If so, run `PORT=8000 python -m backend.app`.

## How it works

1. **Collect.** Search the MapQuest API around the center of every neighborhood.
2. **Locate.** Remove duplicate results, then use the neighborhood boundaries to work out which one each place is in. This leaves about 44,000 labeled places.
3. **Count.** Tally the places in each neighborhood by type.
4. **Match.** Compare the *share* of each type between neighborhoods. Types the user cares about count three times as much.

The first three steps are in [`pipeline/`](pipeline/build_counts.py), and their output is saved in `data/`. The matching is in [`backend/recommender.py`](backend/recommender.py). Flask serves it as a JSON API, and the React frontend draws the maps with D3.

## A problem worth fixing

The team's 2023 paper named a risk: the tool might give similar results whatever the user picked. The rebuild tests for that, and the risk was real.

The course version compared raw counts. On this data, that method put the same small D.C. neighborhood in the top three for 52% of Chicago. Neighborhoods with few places of any kind sit close to everything when you measure distance between counts.

Comparing shares instead of counts takes size out of the question:

| | Raw counts | Share of places | Chance |
|---|---|---|---|
| Chicago neighborhoods given the same top-three D.C. pick (lower is better) | 52% | **32%** | |
| Split-half test, Chicago (higher is better) | 13% | **34%** | 1% |
| Split-half test, D.C. (higher is better) | 10% | **55%** | 3% |

The split-half test randomly divides each neighborhood's places in two, then checks whether one half can find its other half. Run `python -m backend.evaluate` to reproduce the table. [docs/method.md](docs/method.md) has the details.

## Limits

- The place data is from April 2023, and each MapQuest search returned at most 500 results. Counts are a sample, not a census.
- "Similar" means a similar mix of places. It says nothing about cost, safety, transit or how a neighborhood feels.
- The rebuilt method hasn't been checked with people who know both cities. The team did ask people who had lived in both about the 2023 version, and one match they highlighted, Wicker Park with the U Street Corridor, is also the top match here.
- A few neighborhoods have under 50 places in the data. The app flags them when it recommends one.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
npm --prefix frontend test
```

## The 2023 version

These screenshots are from the team's final paper. They show the course app, not the rebuilt one above. You picked a neighborhood, activities and a time of day, and it highlighted three D.C. neighborhoods.

| Choosing a neighborhood | Results |
|---|---|
| ![2023 app: a form with Wicker Park, gyms, cafes and morning selected, beside a map of Chicago](docs/2023/input.png) | ![2023 app: a pie chart for Columbia Heights beside a map of D.C. with three neighborhoods highlighted](docs/2023/results.png) |

The team's [project poster](docs/2023/poster.jpg) covers the data, method and experiments from 2023.

## Credits

Neighborhood boundaries come from [Click That Hood](https://github.com/codeforgermany/click_that_hood). Place data came from the MapQuest Search API.

This began as a group project for CSE 6242 (Data and Visual Analytics) at Georgia Tech in spring 2023, by Erik Centeno, Richard Chomko, Zachary Cox, Noah Sarkey and Harry Schuster. The [original repository](https://github.com/ecenteno7/neighborhoodvizandrec) has the full history. That version also weighted places by rideshare and taxi drop-offs at different times of day, using Chicago (2022) and D.C. (2021) trip data that isn't included here.

The team's final paper says all five members contributed a similar amount of effort. It doesn't list individual roles, so the next paragraph is based on the original repository's commit history, the project plan and Richard's own account.

**Richard Chomko** wrote the original place-data pipeline: the MapQuest collection, the duplicate removal, the matching of places to neighborhood boundaries, and the category counts this app runs on. Richard also worked on the team's D3 visualization and user preference survey.

In December 2026, Richard rebuilt the project with Claude Code so that it runs without outside services. The rebuild has a new matching method, evaluation, interface and tests.
