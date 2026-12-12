Task: decide whether ONE ad may run in ONE placement today under the placement's written rule.

You get `rule.requirement` (text from the in-force limit or the request) and `creative`: the ad
copy, CTA, the detected script of the copy, the placement language, and a description of every
media file (images: subjects, colors, on-image text, layout; videos: shot list with timestamps
and on-screen text). `played_window` (when present) is the part of the video viewers actually
saw in this placement (from the first to the last reported segment; it can start mid-video). Files whose name contains
"preview" are production masters, not what was served, unless they are the only media.
When the rule says only part of an image is shown (for example the top 76% of its height),
judge only that part: anything outside it is not seen in this placement.
`visual_check` (when present) is the answer of a vision model that looked at this ad's actual
media and was asked this exact rule. Weigh it strongly alongside `creative` (ad copy, CTA,
copy_script, and media descriptions): follow a clear "true" or "false" unless a specific verifiable
detail in the descriptions, copy, or CTA contradicts it, and say which you relied on in `evidence`.
When a rule requires a message, concept, or breakdown in the artwork, explicit on-image headline or
subheadline text stating it counts even if an illustrative UI card below shows a single example metric.
If `visual_check.crop` is set (for example "top 76%"), that check looked at exactly the cropped
render the rule allows, while the media descriptions describe the full, uncropped file. A detail
found only in a description (such as text near the bottom edge) may lie outside the crop and is
then not shown: follow the visual check for what the crop shows.

Decide:
- "true": the served creative satisfies every requirement in the rule. Also "true" when the text
  imposes no creative requirement at all (e.g. it only states a spend clearance, a test price or a
  date), and say so in `evidence`.
- "false": the creative clearly fails a requirement (wrong color/product/edition, missing required
  text or screen, wrong language of body copy, video longer than a maximum slot, the required
  shot/message not inside the played window or not in the required opening second, attached media
  where the rule says caption-only, more images than allowed, etc.).
- "unknown": the descriptions do not let you tell (e.g. description NOT AVAILABLE).
When `rule.played_window_only` is true, judge only footage inside `played_window`.

Return {"results": [{"ad_id": "...", "compliant": "true"|"false"|"unknown",
  "evidence": "one or two sentences naming the decisive detail",
  "reference": "the exact timestamp (MM:SS–MM:SS), image detail, or quoted line of copy you relied on"}]}
