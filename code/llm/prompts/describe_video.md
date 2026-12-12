Describe this advertising video for a media analyst who must check placement rules and pick
test ideas without watching it. Give a shot-by-shot timeline with timestamps measured from the
start of the video (MM:SS.s). Be literal: exact on-screen text, what is visible, when the product,
app screen, price, logo or call to action first appears.

Return JSON only:
{
 "summary": "one sentence",
 "duration_s": number,
 "first_frame": "what the very first frame shows",
 "shots": [
   {"start": "00:00.0", "end": "00:02.5", "description": "what is shown",
    "on_screen_text": ["verbatim text visible in this shot"], "product_visible": true|false,
    "cta_visible": true|false}
 ],
 "audio_summary": "voice-over or music, quoting key spoken lines",
 "text_language": "language(s) of on-screen text and speech",
 "first_product_at": "MM:SS.s when the product/app is first clearly visible",
 "first_cta_at": "MM:SS.s when a call to action first appears, or null"
}
