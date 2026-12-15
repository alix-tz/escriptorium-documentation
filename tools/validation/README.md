# GIF validation app

Local review tool (standard library only, bound to 127.0.0.1) for the GIFs in `docs/img/`.

```sh
python -m tools.validation --open            # http://127.0.0.1:8765, compares with git ref `main`
python -m tools.validation --base v26.07      # compare with another ref
```

- **Review** (`/`): new GIF next to the one on the base ref, the docs pages/captions that use it,
  a 1 frame/second contact sheet, and Approve / Needs work / Reject with a note.
  Keys: `A` approve, `N` needs work, `R` reject, `U` reset, `J`/`K` next/previous, `F` frames.
- **Summary** (`/summary`, `/summary.md`): counts per verdict, regenerated-but-unreviewed, referenced GIFs
  still showing the old UI, GIFs over the 3.5 MB budget, unreferenced GIFs, and the list to re-record.
- Verdicts are saved in `tools/validation/verdicts.json`. If a GIF is re-recorded after you reviewed it,
  its verdict is flagged "changed" and goes back to pending.
- Needs `ffmpeg`/`ffprobe` for the frame sheet and the duration/size info.
