# Arabic site - how to add a recovered part

Live page: https://hossamtawfek666.github.io/drosi-arabic/
Repo: hossamtawfek666/drosi-arabic (public, Pages from `main`)
Release: `videos-v1`, id **496325907**, assets are the mp4s.

## Source of truth
- `site-structure.json` - every lesson and part: `n`, `title`, `file`, `bytes`, `duration_s`, `status`.
  `status` is one of `hosted`, `cdn-blocked`, `pending`.
- `build.py` - turns `site-structure.json` into `index.html`. Run `python3 build.py` after any edit.
- `index.html` - generated; do not hand-edit unless you have no other choice.

## Publishing a recovered part
1. Encode the mp4 (see the encode notes below) as `M4_ARB_<LESSON>_P<NN>_300p.mp4`.
2. Upload to the release:
   `POST https://uploads.github.com/repos/hossamtawfek666/drosi-arabic/releases/496325907/assets?name=<file>`
   with header `Authorization: token <PAT>`, `Content-Type: video/mp4`, body = the file.
3. In `site-structure.json` set that part to
   `"status": "hosted", "file": "<name>", "bytes": <exact size>, "duration_s": <ffprobe duration>`.
4. `python3 build.py`
5. Push BOTH files with the contents API (GET the current `sha` first, then PUT):
   `PUT https://api.github.com/repos/hossamtawfek666/drosi-arabic/contents/<path>`
   body `{"message": "...", "content": "<base64>", "sha": "<current sha>"}`
6. Wait 60-90s for Pages, then check `https://hossamtawfek666.github.io/drosi-arabic/?v=<random>`
   and confirm the video element reports the right duration.

## Card markup build.py produces
    <div class="pcard"><div class="pt">N. TITLE</div>
      <video controls preload="none" playsinline src="https://github.com/hossamtawfek666/drosi-arabic/releases/download/videos-v1/FILE"></video>
    </div>

If you must edit `index.html` directly, replace the `<div class="na">...</div>` inside that part's
`.pcard` with the `<video ...>` line above, keeping the surrounding `.pcard` and `.pt` divs.

## Dorosak access
- Lesson ids: 4X1A `9a029453-288a-42ac-865f-fc2a54dbdf6e`, L13 `472ed3b9-7d58-443a-9195-49c74fa361c1`,
  L14 `e7ed6148-1d4e-453d-9d7b-e999741eaa33`, L15 `ba20d77b-eaf5-4c14-ab8b-19e51aef3a3c`.
- NEVER touch مهمة الأسبوع الثاني: `db072042-2304-4ac9-a871-540a8b6b37de`.
- In the signed-in cloud browser on https://drosak-app.pages.dev, run JS:
  `POST /api/play {lesson_id, part}` -> `{ok, token}` -> `GET /api/resolve/<token>` -> `{ok, url}` (vidmoly embed)
  -> fetch that embed page -> first `https://....m3u8` in the HTML -> fetch the master.
  Wrap every fetch in an `AbortController` with a 20s timeout; a bare fetch throws "Failed to fetch".
  Space calls ~62s apart, the site rate-limits `/api/play`.
- Then curl the master, take the `index-v1-a1.m3u8` variant, curl it, and **curl segment 1**.
  Master 200 means nothing: a node can serve the playlist and 403 every segment.

## Segment download + encode
- Download every segment URL from the variant playlist with 4-way parallel curl into `/tmp/segX/NNNN.ts`.
- VERIFY: every file size must be `% 188 == 0` (TS packet size). Re-fetch the ones that are not.
- Sum the real per-segment durations with ffprobe; that total is the ground truth.
  The playlist `EXTINF` sum is fake on this host (server writes 20.0 for every segment).
- Encode in groups of ~21-42 segments: `ffmpeg -f concat -safe 0 -i list.txt -c copy group.ts`,
  then one pass per group, no `-ss`/`-t`:
  `-vf scale=534:300:flags=lanczos,unsharp=5:5:0.6:5:5:0.0 -c:v libx264 -preset veryfast -crf 19
   -profile:v high -pix_fmt yuv420p -c:a aac -b:a 64k -ac 2 -f mpegts`
  (about 65-80s per 21-42 segments on one core).
- Concat the groups with `-c copy -movflags +faststart`; the total must match the segment sum within ~0.5s.

## Remaining work at handover
24 of 26 published. Still blocked at the CDN, both on node `prx-1331-ant-q` (403 at the master):
- L13 P05 - lesson `472ed3b9-7d58-443a-9195-49c74fa361c1`, part 5
- L15 P01 - lesson `ba20d77b-eaf5-4c14-ab8b-19e51aef3a3c`, part 1

The 17 PDFs in lectures 13/14/15 live on `files.coursatk.online`, which answers 403 to everything,
even in the browser with the account session. They need Hassan to upload them.
