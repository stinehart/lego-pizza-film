# Lego pizza film

A 721 Studios short film. [Watch or download it here](lego-pizza-film.mp4) (3:46, with sound).

- Written and created by Stephen T. Stinehart
- Art Director and Director: Brian Stinehart

It is a short film in its own right, and a rendering test for a possible larger experimental film.

## How it's made

Everything is built and animated in code: brick models and minifigures in Blender (Cycles), 12 poses a second like stop-motion, with voices, music and sound effects synthesized for the film.

| File | What it does |
| --- | --- |
| `index.html` | Player page with a Stream to device button |
| `src/textures.py` | Paints the printed faces, shirts and signs |
| `src/lego.py` | Brick and minifigure modelling kit |
| `src/world.py` | The cast, bike, props, house and street |
| `src/film.py` | Every shot, posed frame by frame, and the renderer |
| `src/voices.py` | Character voices |
| `src/sound.py` | Score, jingle, effects and mix |
| `src/credits.py` | Credit roll |
| `src/assemble.py` | Final cut and color |

## Rebuild

```
pip install bpy numpy scipy pillow kokoro-onnx soundfile
python src/textures.py
./render_all.sh                      # a few hours on 4 CPU cores
python src/voices.py MODEL_FOLDER    # holds kokoro-v1.0.onnx and voices-v1.0.bin
python src/sound.py
python src/credits.py credits.mp4
python src/assemble.py picture.mp4
```

Then join `picture.mp4` and `credits.mp4` and add `audio/mix.wav` with FFmpeg.

Fonts in `assets/` are from Google Fonts under the SIL Open Font License.
