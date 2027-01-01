# Sensor Fusion

A textbook on sensor fusion for autonomous vehicles: point-set registration and lidar odometry, localization in a map, target tracking and data association, clock synchronization and calibration, and learned components. It continues [*State Estimation*](https://github.com/mvarble/state-estimation), and every algorithm it presents is quoted from the Python package in `code/`, which is tested and which computes the book's figures.

It is written in the conventions of the [mesearch](https://github.com/mvarble/mesearch) packages and built as a static site:

```sh
npm install
(cd code && uv sync)   # NumPy, SciPy, pytest
npm run test:code      # the package's tests
npm run dev            # live site while writing
npm run build          # static site in build/
```

`npm run dev` and `npm run build` first run the programs in `code/examples/`, whose results the figures plot. [uv](https://docs.astral.sh/uv/) runs the Python side.

`AGENTS.md` holds the writing conventions, the notation, how code is quoted, and how the hierarchical numbering works.

## Publishing

Every push to `main` runs `.github/workflows/build.yml`. The workflow runs the package's tests, the numbering test, the notation lint and the build, then publishes `build/` to GitHub Pages at <https://mvarble.github.io/sensor-fusion/>. Pull requests and other branches are checked and built but not published. For the workflow to publish, the repository's Pages source must be set to GitHub Actions: Settings → Pages → Build and deployment → Source.

The site is served under a path prefix, which `BASE` sets at build time, for example `BASE=/sensor-fusion npm run build`. The workflow takes the prefix from the Pages configuration, so a custom domain also works.
