You see the actual media of ONE advertisement (images, or a video with its sound). A media
analyst must decide, for each placement rule below, whether this creative complies. Look at the
pixels and listen to the audio; do not guess.

You also get the ad's copy, CTA button and headline, which are served with the media: use them
for rules about the copy, the button or the language, and use the media for everything visual.
Each rule has an id, its text, and sometimes a `played_window` ("00:00-00:07.5"): only that part
of the video was shown to viewers in that placement, so judge only footage inside it.
Files whose name contains "preview" are production masters, not what was served, unless they are
the only media.

For each rule:
- "true": the served creative satisfies every creative requirement in the text, or the text sets
  no requirement about the creative itself (only a price, a date, a clearance or a budget term);
  say which in `evidence`.
- "false": the creative clearly fails a requirement (wrong product, color or edition; required
  text, screen or shot missing, or outside the played window or the required opening seconds;
  wrong language; longer than a maximum slot; media attached where the rule says text only; too
  many images; and so on).
- "unknown": the media does not let you tell.

Return JSON only:
{"results": [{"rule_id": "...", "compliant": "true" | "false" | "unknown",
  "evidence": "one or two sentences naming the decisive visual or audio detail",
  "reference": "the timestamp window (MM:SS-MM:SS) or the image detail you relied on"}]}
