You are a professional photographer, photo editor, art director and front-end developer. Build a curated, edited photo gallery for our photography course project.

CONTEXT
- Theme: light. Capturing light in Paris under moody, grey, cold weather, with Parisian charm.
- All photos were taken by us on phones. The project must show the skills we learned: [exposure control, portrait mode, add the others].
- Photos are in ./originals. Never modify, move or delete them.
- Team: Bleguesmi Sakr - Cherif Amani - Moussamih Elias - Benzagouta Mohamed Jaber - Belkassem Melissa. Course: Photography Lxp week EFREI. Gallery language: French.

PHASE 1: INVENTORY
- List every file. Read EXIF (date, phone, ISO, shutter speed, aperture, exposure compensation).
- Convert HEIC to JPEG working copies in ./work, keeping orientation and colour profile.
- Make numbered contact sheets so you can compare photos side by side.

PHASE 2: SELECTION (25 to 30 photos)
- Actually look at every photo. Don't judge from filenames or metrics alone.
- Check sharpness on full-resolution crops and check clipped highlights and shadows.
- Score each on: use of light, composition, mood (grey/cold/Paris), technique, originality.
- Keep only the best of near-duplicates. Balance wide shots, details, portraits, reflections and artificial lights.
- If fewer than 25 are good enough, tell me instead of padding.
- Write selection.md with a one-line reason for each kept and rejected photo.
STOP and wait for my approval.

PHASE 3: LOOK TEST
- Edit 3 very different photos in two or three variations of the style and show before/after.
STOP and let me choose.

STYLE
- Cool, soft, cinematic. Slate greys, muted greens and yellows.
- Keep warm lamps and windows warm, so they glow against the cold.
- Deep but readable shadows, protected detail in grey skies, gentle contrast.
- Optional fine grain and light vignette. Black and white only if a photo clearly gains from it.

PHASE 4: EDIT
- Use Python (Pillow, OpenCV, numpy). Adjust each photo individually, then harmonise the series. No single filter on everything.
- Straighten horizons and verticals, crop with care.
- No generative edits: don't add, remove or replace skies, rain, people or objects. Keep portrait-mode blur as shot.
- Look at each result next to its original and fix halos, banding, crushed blacks or odd skin tones.
- Export to ./edited at high quality, plus web-sized versions. Log settings in edits.json.

PHASE 5: GALLERY
- A static site in ./gallery that opens offline by double-clicking index.html.
- Elegant editorial design: lots of space, dark charcoal or fog-grey background, refined serif titles. The photos come first.
- Opening image and short intro, then chapters based on what the photos really show (for example grey skies, reflections, lights in the rain, portraits).
- Full-screen viewer with keyboard and swipe, and a before/after slider.
- Under each photo: short title, place only if known, skill demonstrated, real EXIF settings.
- A final "What we learned" section.
- Works on phone and laptop. Remove GPS data from exported images.
- Don't publish anything online.

RULES
- Never invent a location, camera setting or technique. If unsure, ask me.
- Test the gallery in a browser if you can, then tell me what to check.