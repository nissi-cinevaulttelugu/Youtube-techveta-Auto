# Generated videos

All videos generated in this workspace go in this `videos/` folder.

| File | Topic | Source project |
|---|---|---|
| `ai-venaka-parugu-final.mp4` | Assala endhukani janalu andharu AI venaka parugeduthunnaru? (9:16 Short) | `projects/ai-venaka-parugu/flow3d/final.mp4` (same copy) |
| `youtube-monetization-process-telugu-final.mp4` | YouTube monetization process proper ga Telugu lo (16:9, cloned VO v2 natural pace + animated motion graphics/SFX v3, 2:51, md5 `94bcd96d1f0cb356f2e61dfecf7ed65c` (v3.1 noise-fixed audio)) | `projects/youtube-monetization-process-telugu/flow3d/final.mp4` (same copy) |
| `youtube-monetization-500-subs-final.mp4` | 500 Subs = Money Start? Level 1 (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-500-subs-final.mp4` (same copy) |
| `youtube-monetization-1000-subs-final.mp4` | 1000 Subs Ki Ad Revenue (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-1000-subs-final.mp4` (same copy) |
| `youtube-monetization-earnings-payment-final.mp4` | Meeke 55% — Earnings + Payment (9:16 Short, cloned VO, full-video CTA) | `projects/monetization-shorts/flow3d/youtube-monetization-earnings-payment-final.mp4` (same copy) |
| `whatsapp-scam-alert-final.mp4` | WhatsApp Scam Alert Setting ON (9:16 Short remake of youtube.com/shorts/f-Euj2PIK5E — VIJAY in-scene stills + phone mocks, cloned VO, 1:12, md5 `c7a6516600c61c56c7a6037dad6393a5`, -14.0 LUFS) | `projects/whatsapp-scam-alert/flow3d/whatsapp-scam-alert-final.mp4` (same copy) |
| `pen-cap-hole-final.mp4` | Pen cap paina chinna rendhram endhuku untundhi? (9:16 Short, user exact script 4 scenes, cloned VO, 0:35, md5 `479e6f369b49525f8261dbb5d08750fa`, -14.1 LUFS) | `projects/pen-cap-hole/flow3d/pen-cap-hole-final.mp4` (same copy) |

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

WhatsApp scam alert Short remake (2026-12-26): user-supplied reference Short
(youtube.com/shorts/f-Euj2PIK5E, ~45 s) remade in the same format — VIJAY in-scene
stills (reference-image likeness, mustard tee) + topic-fit phone mocks (Settings >
Account > Scam Alert ON, scam-warning chat, Continue/Stop), 12 lines cloned with
the TechVeta profile (Actions run 51887427914, seeds 4001+i), noise-cleaned VO,
two-pass loudnorm -14.0 LUFS / TP -1.4, 1:12. Same-format note: the source file
cannot be downloaded in the sandbox and the OpenJutsu swap / 302 lip-sync tools
need a GPU / 302.AI API key respectively, so the character appears as in-scene
stills (lip-sync-ready). Drive Shorts trio: video `1MKsJU0TZVnx7U2D24f2SKOROofrFR6he`
(26,209,787 B), SEO `1qox6aNkoA-K3dwIbRaGiiqF4Mx-GwMrV`, thumb
`1VRbOqneFV2t9IZXFUkPN1gUcdvvtwcH3`.

v2 lip-sync (2026-12-26): user supplied the original video file (Drive
`1FAmKnIPvZkuMgCHMxUt_mq67prdYpeA1`, 45 s 2160x3840). Its shot structure
(presenter <-> phone close-ups <-> graphic inserts) is mirrored in the edit.
Frontal VIJAY segments lip-synced to the cloned VO with Wav2Lip GAN on CPU
(Actions test 51896929274 + full 51897258882; clips in `lipsync_test/seg01.mp4`,
`lipsync_full/seg02,03,06,10,11,12.mp4`), shield + hacker graphic inserts at
the original's insert points. v2 replaces v1 in Drive Shorts (old video
`1MKsJU0TZVnx7U2D24f2SKOROofrFR6he` trashed; new
`15boRjwzy2Hv5oHt6QR9xQ7Nq-67bB8W7`, 17,561,352 B); SEO/thumbnail unchanged.

v3 correction (2026-12-26): user rejected the lip-sync version — lip-sync
removed entirely from GitHub (Wav2Lip clips, workflows, v2 edit spec and the
assets/lip-sync library deleted; docs updated to match). Video restored to
v1 in GitHub and Drive (md5 `c7a6516600c61c56c7a6037dad6393a5`): Drive v2
video `15boRjwzy2Hv5oHt6QR9xQ7Nq-67bB8W7` trashed, restored v1 uploaded as
`1g-nXSlbiKmi82l_CObFga759TuEoLtJP` (26,209,787 B). SEO/thumbnail unchanged.

Pen cap hole Short (2026-12-26): user-supplied exact script (4 Telugu
dialogues used verbatim, Telugu script) built in the same format — VIJAY
in-scene stills (reference-image likeness, same costume all scenes) + macro
pen-cap hole shot + 3D airflow cutaway + TechVeta subscribe end card,
soft shimmer music bed under the voice, element SFX. VO cloned with the
TechVeta profile (Actions run 51912749894, seeds 5001+i), noise-cleaned,
two-pass loudnorm -14.1 LUFS/TP -1.5, 0:35 (natural pace per script rule 12).
No lip-sync (removed at user's instruction). Drive Shorts trio: video
`1j8oLRfE4g6ZKVBvFu4OVqItMEbtVpp6Q` (14,775,812 B), SEO
`1VSly4Vjg_9CZ81j3XzXpsZ41AwnTJveT`, thumb `1qYjz3xu2FLTReUsJ6FSuN6iubGXVXFhn`.

Monetization 2027 package (2026-12-27): 1 Long (16:9, 7:23, 1920x1080) + 3 Shorts
(9:16, 61.9s/61.9s/59.8s). Long = 104 cloned TechVeta lines (56 base run
52040516740 + 48 extras batches 52070229539/52070232544 interleaved per
vo/seq.json), two-pass loudnorm -14.0 LUFS. Shorts = 17 lines each (base run
52040519712 + extras run 52049966429), -14 LUFS. Facts verified vs YouTube
Help (Feb 1 2027: new applicants 1000 subs + 8000 watch hours / 20M Shorts
views; existing YPP safe, terms accept by Jan 31 2027; pending applications
officially unclear - video says apply early). Drive Long trio: video
`1f9Nix8DlR2vZuBMVNxoQKh03b9GFeow7`, SEO `1qAjf4X7d1dnXtjUGobyVcYOw9vJvLnbP`,
thumb `1toWWWCAbQS8ovyCqaGkjeFQnMqkHz_ev`. Drive Shorts trios: s1 video
`1ZuiU13KEvsN_N22pry1Jm4ZBWK5VRNEX` SEO `162i5C-T2hWcg9lK8xzYbnWBPsTS5IxnS`
thumb `10rHufeaH-bIUBjHQJDAaELudWAWSJHCq`; s2 video
`190A0RAS8XJ3K0ckRkj8dp_QGh6gHQwWN` SEO `1ibdh8ZinXorrc17aSFinv2K1NIwm9Coq`
thumb `1MfyIYRX_lAn2LjN_GWzavTKgmg_r8KoX`; s3 video
`1IclByo4R2SkLXceqnfaRII3OO_9SiFux` SEO `1h4Ba3lJG2dnFAwnvQpjsuP1bQtstuL9S`
thumb `1jJpPRL4QRvtK7AtZWij8z2W7aXZz2IPC`.
