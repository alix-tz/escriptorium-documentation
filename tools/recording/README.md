# Documentation GIF recorder

Regenerates the GIFs/PNGs in `docs/img/` by driving a running eScriptorium instance with
Playwright and converting the video with ffmpeg. Re-run it after each release.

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
# models: htrmopo get <doi> inside the web container, copy the .safetensors to ~/escriptorium-demo-models/
#   ppocrv6_medium.safetensors, dfine_ladas_medium.safetensors   (see scenarios/models.py)
```

Optional extras used by some scenarios:

- **Search** (`search/` GIFs and screenshots): add an Elasticsearch 8 service to the demo stack (single node,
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
