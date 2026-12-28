# Birdfy clip scoring protocol (batch 2026-11-05 to 2026-11-11)

This protocol continues the coding rules used in the earlier `birdfy_rows_*.xlsx` batches and adds the side-time columns David asked for on 2026-11-12.

## Inputs

- Clips: `raw_clips/YYYY-MM-DD_HHMMSS.mp4`. They are 2304x1296 at 15 fps, up to about 30 s long. The name gives the clip start time (America/New_York).
- `manifest.csv` maps each file to its Birdfy card time and Birdfy label.
- Frame sheets: `/usr/local/bin/python3 -I scripts/sheet.py CLIP OUT.jpg --start S --end E --fps F --cols C --width W [--crop x,y,w,h]`. Each frame is stamped with its time, and a cyan tick at the bottom marks the image centre. Write sheets under `sheets/<date>/`. View them with the Read tool.

## Feeder sides (most important rule)

- The camera faces the bird, so the sides are mirrored. The **image-left** tray is **feeder RIGHT**, and the **image-right** tray is **feeder LEFT**.
- The boundary between the trays is the **image centre, x = 1152** of 2304 (the cyan tick). Earlier batches found the seed type changes near x = 1150. The divider itself is usually not visible.
- In the spreadsheet, Left* columns mean feeder left (image-right) and Right* columns mean feeder right (image-left).

## Who gets a row

- One row per individual animal per clip. If two birds are on the feeder at once, give each its own row (`individual` 1, 2, ...) and track each one separately.
- Write clips with no animal (person only, owner refilling, empty, wind, insect) as one row with `individual` 0 and a short note. These do not become data rows. Describe people only as "person" or "owner" and what they do at the feeder, with nothing more about them.
- Species: identify from field marks and give them in the notes. The Birdfy label is only a hint and is often wrong. "Animals" usually means Eastern Gray Squirrel. Use `sex_if_known` only when it is clear (for example a male or female cardinal).

## Pecks (same as earlier batches)

- A peck is the bill striking into a tray. Count it on the side where the bill lands: image-left is feeder right, image-right is feeder left.
- Seed handling, cracking, chewing and holding are not pecks. Neither are head turns, looking down without contact, or the bill resting on the rail.
- Pecks are **blank for squirrels** (and other mammals), always.
- Fast blurred bouts (wrens, chickadees, woodpeckers): give your best count and a range in `peck_range`.
- Method: run a 4 fps pass over the whole clip. For each head-down moment, check 15 fps at higher zoom, using `--fps 15` over that short window and `--crop` on the trays if needed. Record `peck_times_s`, separated by semicolons.
- `confidence`: high, medium or low. Explain anything low in `notes`.

## Side time (NEW)

David's rule is that **time on a side goes by where the head is**.

- Sample the whole clip at **4 fps**, so each frame stands for 0.25 s. For each individual and each frame in which it is on the feeder (perched on the rim, standing in a tray, or clinging to it), look at the head's horizontal position:
  - head centre left of x = 1152 (image-left): add 0.25 s to `right_time_s` (feeder right)
  - head centre right of x = 1152 (image-right): add 0.25 s to `left_time_s` (feeder left)
- Frames where the animal is on the feeder but the head is hidden (behind the body, past the frame edge, or the lens is blocked): **best guess** the side from body position and posture, add it to that side, and also add 0.25 s to `guessed_time_s`. Say what was guessed in `time_note`.
- Head right on the centre line (within about 5% of frame width): best guess, and count it in `guessed_time_s`.
- Do not count time arriving or leaving in flight, or time the animal is fully out of frame. Mammals (squirrels) get side time too.
- `time_censored`: put `start` if the animal is already on the feeder in the first frame, `end` if it is still there in the last frame, `both` if both, and leave it blank otherwise. Clips stop at about 30 s, so censored times are lower bounds.
- Check: for each individual, left_time_s + right_time_s must equal the number of on-feeder frames x 0.25.

## Seed check

- In `seed_check`, record what is visible in each tray, using feeder-side words (for example "feeder left (image-right): peanuts, black sunflower; feeder right (image-left): striped/tan seed, mealworms"). Also note refills or empty trays. The last batch had LeftSeed "Peanuts, Sunflower" and RightSeed "Safflower, Mealworm". Flag anything that looks different.

## Output

Write `scores/scores_YYYY-MM-DD.csv` with Python's `csv` module (so quoting is correct) and these columns, in this order:

`file, individual, species, sex_if_known, left_pecks, right_pecks, peck_range, confidence, peck_times_s, left_time_s, right_time_s, guessed_time_s, time_censored, time_note, seed_check, notes, birdfy_label`

- One row per individual, or a single `individual` 0 row for a clip with no animal. Every clip in that day's manifest must appear.
- Notes follow the earlier style: say what happens and when, and explain why pecks were or weren't counted. Keep them factual, without padding.
- Save progress after each clip, appending rows, so the work can resume. Before starting a clip, skip any that already have rows.

## Additions after the first batch's blind check (2026-11-15)

- **Peck bouts:** a bout where the head stays down and works the seed counts as one peck per distinct strike, meaning the bill leaves the seed and goes back in. Do not split one continuous dig into a peck for every frame of movement. The largest blind-check disagreement (16 pecks against 5) came from splitting bouts in one scoring and missing them in the other. When unsure, give the middle count and a range.
- **The cyan line** on every sheet, including cropped zooms, marks the true side boundary at x = 1152. Use it for both pecks and side time.
- **Seeds:** the small striped/tan seed in the feeder-right (image-left) tray is the **safflower**. That is what it looks like on this camera. Do not report "no safflower seen". Note only real changes, such as refills, empty trays or mealworms appearing or running out.
- **Helper scripts:** give any helper scripts a name specific to your day, such as `scripts/d1112_*.py`. Shared names were overwritten by other agents in the first batch.

## Peck rule after David's IOA review (2026-11-24)

David checked 43 clips against our scores. Species and side time agreed almost perfectly, but we undercounted pecks: right pecks were 103 against his 124 (about 17% low), and 11 of 13 peck corrections went up. Our scorers were dropping dips because contact with the seed could not be seen. Count the way David does:

- **Count every head-down dip toward the tray as a peck**, even when the bill is hidden by the body, the frame edge, the lens or motion blur. Do not require visible contact.
- **Grabs count.** Picking up a seed, nut or mealworm from the tray is a peck.
- **A blurred lunge or drop toward the seed counts** unless the bird clearly stops short (for example, the head stays above the rim or turns away).
- **Not pecks:** handling or cracking a seed already in the bill, looking around, the bill resting on or tapping the rail with no dip toward the seed.
- **Peck times:** give the best estimate for each dip, even if approximate. `peck_range` should now reflect real doubt about the count, not dips left out of it.
- **Every animal on the feeder gets a row.** Check the whole clip for a second bird arriving after the first leaves; David found one we missed (Nov 19 10:31, a second titmouse).
- **Calibration examples (David's counts):** 2026-11-15_114003 bluebird L2 R8 (we had L1 R0); 2026-11-15_114520 wren R4 (R1); 2026-11-15_114644 bluebird R6 (R3); 2026-11-18_172019 cardinal R1 (R0); 2026-11-18_172716 cardinal L1 (L0).

## IOA result for the peck rule (2026-12-05)

David reviewed the 157 remaining sampled clips (Nov 15-23 remainder, Nov 24-29, Nov 30-Dec 1, Dec 2-3, Dec 4) and agreed with every value, so no corrections were needed. The "count every dip toward the tray" rule from 2026-11-24 stands as written; the higher peck rate it gives (about 30 pecks/min against about 22 before) matches his counts. Record: ioa/david_review_2026-12-05_all_confirmed.csv.

## Standing rules from David's reviews (updated 2026-12-28)

Source: every disagreement in `ioa/irr_ledger.csv` (79 field disagreements over 9 reviews, Nov 24 to Dec 28). Each rule below targets an error that has recurred. Apply them on every clip. After each new review, update the error table at the end of this section.

### 1. Pecks: we now over-count small dips (biggest remaining error)

Since the 2026-11-24 "count every dip" rule, 20 of 32 peck corrections went down. In 8 of those (7 clips) David counted 0 where we counted 1-2. Almost all came from birds standing on a **rail** (back rail, far rail or near rail) and bobbing the head, often backlit, silhouetted near the lens, or at dusk. The dip rule still applies, but a dip has to reach the seed:

- Count a dip only if the head clearly drops **below the tray rim, into the tray area**, at 15 fps. Scanning or a head bob that stays at rim height is not a peck, even if it is directed toward the tray.
- For birds on the **back/far rail**, also require the bill to travel forward over the tray, not just down.
- Backlit, silhouetted or dusk clips: if you cannot see whether the head went below the rim, do not count the dip. Note it in `peck_range` (for example "0-2") and set confidence to low.
- Under-counts still happen in long, fast feeding bouts (for example Dec 11 15:30, 21 against 25; Dec 21 13:29, 4 against 8; Dec 25 17:36, 14 against 21). For any bout of more than about 5 pecks, step through it at 15 fps rather than estimating from 4 fps.
- Calibration (ours -> David): 12-26_134722 YRWA L1 R2 -> 0/0 (rail bobbing); 12-12_121021 bluebird R2 -> 0; 12-15_110921 bluebird R2 -> 0; 12-11_092201 titmouse R1 -> 0; 12-25_124058 bird 2 bluebird R5 -> 1; 12-11_105757 bluebird near lens L8 -> 4; 12-07_153040 woodpecker L4 -> 1.

### 2. Missed animals: brief visits and second birds (7 misses)

David added 7 animals we missed: 11-19_103142 titmouse, 12-10_114616 cardinal (0.25 s), 12-12_143507 Pine Warbler (0.5 s), 12-19_133622 bluebird, 12-21_141628 bluebird (0.5 s), and 12-22_101404 chickadee and titmouse. Most stayed 1 s or less with 0-2 pecks, or arrived while another bird was present or after it left.

- After scoring the main bird, do a **second full 4 fps pass looking only for other animals**: arrivals after the first bird leaves, a bird behind or beside the main one, and touch-and-go landings at the frame edges.
- A landing of even one frame (0.25 s) on a rail or tray gets its own row.
- When birds are flying around the feeder (chases, flocks), check each landing frame individually.

### 3. Species IDs: check the hard pairs explicitly

- **Eastern Phoebe vs Yellow-rumped Warbler, especially at dusk** (12-25_172026 and 12-25_173613 were phoebes). A phoebe is plain grey-brown above with a darker head and **no streaking**, a whitish throat, an upright posture and tail-wagging, and a thin black bill. A Yellow-rumped Warbler has a streaked breast/back, a yellow side patch and a yellow rump. In poor light, if you cannot see streaking or yellow, do not call it a warbler. Say which marks you saw and set confidence to medium or low.
- **Carolina Wren vs sparrows** (12-14_153743 "sparrow" was a wren). A wren has a long white eyebrow, a rich rufous-buff unstreaked breast, a long curved bill and often a cocked tail. White-throated Sparrows have a streaked back, a white throat patch and a conical bill.
- **Common Ground Dove vs Mourning Dove.** A Ground Dove is sparrow-sized with a scaly head and breast, rufous in the wings when flying, and a short tail. A Mourning Dove is larger with a long pointed tail and a plain head. Check size against the tray before calling a Ground Dove.
- **Grackle vs other dark birds.** Note the eye colour, tail shape and iridescence before naming it.
- Species with no Sheet column yet (for example Dark-eyed Junco, Palm Warbler): score them normally and flag them in `notes` so the orchestrator can raise them with David.

### 4. Confidence must mean something

Use `confidence` = low whenever pecks or species rest on a backlit, blurred, dusk or near-lens view, and say why in `notes`. The IOA sample stays random (so agreement figures stay unbiased), but honest confidence lets us check later whether errors concentrate in low-confidence rows.

### Error table (update after each review)

| Review (file) | Clips | Peck over / under | Missed animals | Species errors |
|---|---|---|---|---|
| 2026-11-24 (Nov 15-23) | 43 | 1 / 12 | 1 | 0 |
| 2026-12-05 (Nov 24-Dec 4, all confirmed) | 157 | 0 / 0 | 0 | 0 |
| 2026-12-06 (Dec 5) | 10 | 0 / 1 | 0 | 0 |
| 2026-12-09 (Dec 6-8) | 30 | 3 / 0 | 0 | 0 |
| 2026-12-11 (Dec 9-10) | 20 | 0 / 1 | 1 | 0 |
| 2026-12-26 (Dec 11-19) | 88 | 9 / 5 | 2 | 1 (wren as sparrow) |
| 2026-12-26 (Dec 20-23) | 40 | 2 / 4 | 3 | 0 |
| 2026-12-28 (Dec 24-27) | 40 | 6 / 1 | 0 | 2 (phoebe as warbler) |

Counts are peck fields (left or right) changed, computed from `ioa/irr_ledger.csv`. The aim for the next review is fewer peck over-counts and no missed animals.
