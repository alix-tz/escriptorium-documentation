# Documentation GIF recorder

Regenerates the GIFs/PNGs in `docs/img/` by driving a running eScriptorium instance with
Playwright and converting the video with ffmpeg. Re-run it after each release.

## 0. Quick start: one script

```sh
tools/recording/setup.sh
```

Needs `docker` (with the compose plugin), `ffmpeg`, `python3`, `curl` and a checkout of eScriptorium
(default `~/dev/escriptorium`, with its `variables.env`). It is idempotent, so re-run it after a reboot or a release.
It:

1. checks the prerequisites;
2. creates `tools/recording/.venv` with Playwright, Chromium and the Python requirements;
3. pulls the eScriptorium image (`ESCRIPTORIUM_TAG`, default `v26.10`) and tags it `latest`;
4. starts the throwaway stack `escdocs` on <http://localhost:8080> with Elasticsearch
   (`demo-stack.override.yml`);
5. creates the demo accounts (`seed_user.py`), the Junicode font (`seed_font.py`, downloaded from GitHub) and the demo
   project/images (`seed.py`);
6. downloads the two models (see below);
7. rebuilds the search index and checks that the recorder loads.

Variables: `ESCRIPTORIUM_DIR`, `ESCRIPTORIUM_TAG`, `COMPOSE_PROJECT`, `BASE_URL`, `ESCRIPTORIUM_MODELS_DIR`,
`ESCRIPTORIUM_FONTS_DIR`, `JUNICODE_URL`, `PPOCR_DOI`, `DFINE_DOI`.

Models are downloaded by the script with `htrmopo get` (inside the web container) and stored in
`~/escriptorium-demo-models/`: PP-OCRv6 medium ([10.5281/zenodo.21788410](https://doi.org/10.5281/zenodo.21788410),
saved as `ppocrv6_medium.safetensors`) and D-FINE LADaS medium
([10.5281/zenodo.18715373](https://doi.org/10.5281/zenodo.18715373), saved as `dfine_ladas_medium.safetensors`).
Override the DOIs with `PPOCR_DOI` / `DFINE_DOI`. Only the model, predict and train GIFs need them.

Then record with the venv: `source tools/recording/.venv/bin/activate && python -m tools.recording --list`.
The full run takes about 30 minutes. Stop the stack with
`docker compose -p escdocs -f <escriptorium>/docker-compose.yml -f tools/recording/demo-stack.override.yml stop`.

The sections below describe the same steps by hand.

## 1. Start a throwaway demo instance (never your own data)

From an eScriptorium checkout, using the **released image** (not the dev override, which
bind-mounts source code):

```sh
docker pull registry.gitlab.com/scripta/escriptorium:v26.10        # the release to document
docker tag  registry.gitlab.com/scripta/escriptorium:v26.10 registry.gitlab.com/scripta/escriptorium:latest
docker compose -p escdocs -f docker-compose.yml up -d              # separate project = separate volumes
docker compose -p escdocs exec -T web python manage.py shell < tools/recording/seed_user.py
```

This creates three accounts (password `docs-demo-password`): `docs-demo` (regular user, used for almost every
GIF so no admin features show), `docs-colleague` (second regular user, for sharing/teams) and `docs-admin`
(superuser, only for the Administrators page). To record as another account:
`ESCRIPTORIUM_USER=docs-admin python -m tools.recording --gif ...`.

Then seed data and models:

```sh
python -m tools.recording.seed                 # project + document with the demo images
# models: `htrmopo get -o DIR 10.5281/zenodo.21788410` (PP-OCRv6 medium) and `... 10.5281/zenodo.18715373`
#   (D-FINE LADaS medium) inside the web container; copy medium.safetensors -> ~/escriptorium-demo-models/ppocrv6_medium.safetensors
#   and ladas_m.safetensors -> dfine_ladas_medium.safetensors   (see scenarios/models.py; setup.sh does it)
```

Optional extras used by some scenarios:

- **Search** (`search/` GIFs and screenshots; `demo-stack.override.yml` already does this): add an Elasticsearch 8 service to the demo stack (single node,
  `xpack.security.enabled=false`) and set `DISABLE_ELASTICSEARCH=false` and `ELASTICSEARCH_URL=http://es:9200` on the
  `web` and `celery` services. The index is rebuilt before each search scenario with `search_index_cmd`
  (`manage.py index`).
- **`shell_cmd`** in `config.yaml` runs Python in the Django shell of the demo web container. Scenarios use it
  off-camera to reset sharing, teams, training collections, task reports or invitations. Adjust the container name.

## 2. Record

```sh
pip install -r tools/recording/requirements.txt && playwright install chromium   # ffmpeg is also required
python -m tools.recording --list
python -m tools.recording --gif predict/predict_segmentation.gif
python -m tools.recording --page predict
python -m tools.recording --check              # find scenarios broken by UI changes
```

`--check` writes no files but **actions still run** (they start real tasks). Scenarios that depend on
each other run in manifest order (segment -> regions -> transcribe).

## Trimming idle moments

Recordings are post-processed to cut stretches where nothing moves (no pointer, no page change), keeping a
short hold (`gif.trim_static` in `config.yaml`). The same step works on any existing GIF:

```sh
python -m tools.recording.trim_static docs/img/predict/*.gif --dry-run   # report only
python -m tools.recording.trim_static docs/img/predict/*.gif             # in place
python -m tools.recording.trim_static a.gif -o b.gif --hold 0.4 --min-freeze 0.5
```

A frame counts as still when no pixel changed by more than `--threshold` (default 30/255) since the previous
frame; the maximum is used, not the mean, so a lone pointer or typed character counts as movement.
Re-trimming an already trimmed GIF is cheap but re-quantises colours; prefer re-recording for final output.

## Screenshots

Entries ending in `.png` are screenshots: the scenario only has to leave the page in the right state
(see `scenarios/shots.py`); the file is saved when the scenario returns.

## Slow set-up before recording

Give a scenario a `prepare(cfg)` attribute (`my_scenario.prepare = fn`) for slow off-camera set-up (resetting data,
creating invitations...). It runs before the video context is created, so it never ends up in the GIF.

## Extending

- Add the output path and `module:function` to `manifest.yaml`.
- Write the scenario in `scenarios/<module>.py`; use `session.start()` and the `Actor` helpers in
  `human.py` (`click`, `type`, `drag`, `move_to`, `wait`) so recordings are paced and show the cursor.
- Put selectors in `selectors.py`. Pace/size/fps are in `config.yaml`.
- Recordings start already logged in with cookie consent accepted; set `fn.anonymous = True` to opt out.
