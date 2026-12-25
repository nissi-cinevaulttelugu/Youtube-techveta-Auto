# Generated videos

All videos generated in this workspace go in this `videos/` folder.

| File | Topic | Source project |
|---|---|---|
| `ai-venaka-parugu-final.mp4` | Assala endhukani janalu andharu AI venaka parugeduthunnaru? (9:16 Short) | `projects/ai-venaka-parugu/flow3d/final.mp4` (same copy) |
| `youtube-monetization-process-telugu-final.mp4` | YouTube monetization process proper ga Telugu lo (16:9, cloned VO v2 natural pace + animated motion graphics/SFX v3, 2:51, md5 `94bcd96d1f0cb356f2e61dfecf7ed65c` (v3.1 noise-fixed audio)) | `projects/youtube-monetization-process-telugu/flow3d/final.mp4` (same copy) |
| `youtube-monetization-500-subs-final.mp4` | 500 Subs = Money Start? Level 1 (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-500-subs-final.mp4` (same copy) |
| `youtube-monetization-1000-subs-final.mp4` | 1000 Subs Ki Ad Revenue (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-1000-subs-final.mp4` (same copy) |
| `youtube-monetization-earnings-payment-final.mp4` | Meeke 55% — Earnings + Payment (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-earnings-payment-final.mp4` (same copy) |

SEO files live here too as `<topic-slug>-seo.txt` (Shorts SEO: titles,
description, tags/hashtags; Long SEO: titles, description, tags + chapter
timestamps from the project's `timings.json`), and thumbnails as
`<topic-slug>-thumbnail.jpg` (ratio-matched poster: 1920x1080 for Long,
1080x1920 for Shorts, Vijay visible with the video's title text).

Rule for future videos: every newly generated final video is added to this
folder as `<topic-slug>-final.mp4`, in addition to its project folder copy.

## Drive delivery (user's ratio folders, locked 2026-12-25)

Every finished video is ALSO uploaded to the user's Google Drive folder
`https://drive.google.com/drive/folders/1WLcgXrs0hUcJ74vORSRsGEOf0S00nw77`
by ratio, together with its SEO file:

- **9:16 Shorts → `Shorts/`** (id `1YfsFMeSXBB0XXS0FoHxafpKwxZDuKtFN`):
  `<slug>-final.mp4` + `<slug>-seo.txt` (Shorts SEO) + `<slug>-thumbnail.jpg`.
- **16:9 Long → `Long videos/`** (id `1CndlVCPm0-n4Wq5-m7DsnkiS3aZ4bJgO`):
  `<slug>-final.mp4` + `<slug>-seo.txt` (Long SEO with chapter timestamps) +
  `<slug>-thumbnail.jpg`.

Uploaded 2026-12-25: `youtube-monetization-process-telugu-final.mp4` + SEO +
thumbnail to Long videos; `ai-venaka-parugu-final.mp4` + SEO + thumbnail to
Shorts (verified — video, SEO and thumbnail together in each folder).

Updated 2026-12-25 (v3): monetization video re-rendered on the same topic —
per-line natural-pace cloned VO (speed 0.85, float32; run `51759245517`) and
animated motion graphics (count-up counters, progress bars, ticking
checklist, popping pills) with element-matched SFX. Old Drive video/SEO
moved to trash; new video (id `1i1SPX_PU82X25SOEkYYXOa2955nbuklF`, 62,998,065 B)
+ updated SEO with new chapters (id `1ClGQuNPZOHjDBqSQaSZjktIYrG3H1HRO`) added
in the same Long videos folder; thumbnail unchanged. Folder verified: trio.

Noise fix + Shorts (2026-12-25): long video audio rebuilt clean
(`fix_audio.py` — rumble highpass + head/tail hiss silenced, same timings);
Drive Long video replaced (id `11xqDTaEyYJzkQj_uwy_27bUARbVA93Zu`).
Three monetization Shorts in the same format (9:16, cloned VO reusing the
long video's per-line recordings + 2 freshly cloned CTA lines, animated
elements + matched SFX, ends with "LINK ani comment cheyyandi" CTA) added
to Drive Shorts with SEO + thumbnails; Long folder trio verified.
