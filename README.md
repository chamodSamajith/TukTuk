# Panala yanna ba!

A Sri Lankan three-wheeler driving game for the browser. Overtake everyone, stay out of the wrong lane, and outrun the police to refill your fuel QR to 50 L.

Plain HTML, CSS and JavaScript on a canvas. No build step and no dependencies apart from two Google Fonts.

## Controls

| Key | Action |
| --- | --- |
| ← → or A D | Steer |
| ↑ or W | Go |
| ↓ or S | Brake |
| Space | Horn |
| P or Esc | Pause |
| M | Sound on or off |

On a phone, use the on-screen buttons. The tuk drives forward by itself.

## Rules

- Overtake the target number of vehicles and a traffic cop appears.
- Stay in the right lane for about 2.5 seconds and the police chase you early.
- Escape to 100% and the fuel QR refills to 50 L. Each level has more traffic and faster police.
- The game ends if the police catch you, you collect 5 dents, or the petrol runs out.
- Red cans add 5 L. A thambili fixes one dent.

## Run it locally

Browsers block the voice files when you open `index.html` directly, so use a small web server:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000

## Change the voices

Replace the MP3 files in `voice/` and keep the same names.

| File | Line |
| --- | --- |
| `cop1.mp3`, `cop4.mp3` | Oi nawathiyan! |
| `cop2.mp3` | Oi ohoma hitapan! |
| `cop3.mp3` | Panala yanna ba! |
| `hit1.mp3`, `hit2.mp3`, `hit3.mp3` | Oi koheda yanne, OI! |
| `see.mp3` | Ammata hudu!! |
| `go.mp3` | Shape eke yamu! |

In Microsoft Edge, the game uses the built-in Sinhala voice (Sameera) instead, if it is available.

## Credits

The current clips are computer-generated with the Piper voices `ml_IN-arjun-medium` and `hi_IN-rohan-medium`, trained on Indic TTS speech data. Check the terms of that data before any commercial use.

The fuel QR is a drawing. It does not scan and is not connected to any real service.
