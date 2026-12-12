Describe this advertising image for a media analyst who must check placement rules without
seeing it (exact colors, visible text, products, people, layout). Be literal and specific; do not
guess brand claims that are not visible.

Return JSON only:
{
 "summary": "one sentence",
 "subjects": ["main things shown"],
 "product": "the product or offer shown, with model/edition names exactly as visible",
 "colors": "key colors of the product and background, e.g. 'white upper, navy Swoosh, gum sole'",
 "people": "who is shown and what they do (none if nobody)",
 "on_image_text": ["every piece of visible text, verbatim, in reading order"],
 "text_language": "language(s) of the visible text",
 "logos": ["visible logos or brand marks"],
 "places": "store names, addresses, signs or locations visible",
 "item_count": "how many products/cups/devices/cards are shown",
 "layout": "composition, crop, framing, what is in the top/bottom part, insets",
 "cta_visible": "any call-to-action button or text visible, verbatim, or none"
}
