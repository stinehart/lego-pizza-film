<a href="https://stinehart.github.io/lego-pizza-film/"><img src="images/banner.jpg" alt="Lego Pizza Film. Written and Created by Stephen T. Stinehart. Art Director and Director: Brian Stinehart." width="100%"></a>

<h3 align="center"><a href="https://stinehart.github.io/lego-pizza-film/">▶ Watch the film</a> (3:46, with sound)</h3>

A pizza delivery, a perfect hairdo, and a very bad pickup line. *Lego Pizza Film* is an animated 721 Studios short, taken from six handwritten notebook pages to a finished film with voices, music and credits. It is a short film in its own right, and a rendering test for a possible larger experimental film.

- **Written and Created by** Stephen T. Stinehart
- **Art Director and Director:** Brian Stinehart

## Stills

<p align="center">
<img src="images/bob.jpg" alt="Bob takes off his shades" width="49%">
<img src="images/hey-baby.jpg" alt="Bob winks at Amy" width="49%">
<img src="images/hula-dancer.jpg" alt="The hula pizza dancer on Bob's bike" width="32.4%">
<img src="images/martin.jpg" alt="Martin counts his cash" width="32.4%">
<img src="images/amy-walks-by.jpg" alt="Amy walks by" width="32.4%">
<img src="images/pizza-drop.jpg" alt="The pizza lands on the lawn" width="49%">
<img src="images/gobble.jpg" alt="Amy opens wide" width="49%">
<img src="images/sunset.jpg" alt="Sunset over the street" width="99%">
</p>

## Directing the look

The cast changed a lot between the first render and the final film, through rounds of notes from the writer and the director.

| First render | Final cast |
| --- | --- |
| ![The cast in the first test render](images/cast-first-render.jpg) | ![The final cast](images/cast-final.jpg) |

- **Bob:** brown spiky hair to match the reference photo, with a bigger name tag and dog tags
- **Amy:** long, side-parted hair and a new blouse
- **Martin:** slimmer, back in his black pants, with the shadow that looked like a mustache removed
- **Pizza box:** wider, and it now lands on the lawn

## Brian Stinehart's role

Brian is a robotics specialist, trained artist and teacher with a BFA in Illustration. [More about Brian](https://github.com/stinehart/roby-space-game/blob/main/docs/brian-stinehart.md)

- **Art direction:** set the all-brick look from reference photos and gave notes on character design, props and lighting
- **Story editing:** reviewed the script, made the cuts, and helped shape how Amy's blank face is revealed
- **Directing an AI production:** directed Claude, Anthropic's AI model, which wrote the code that built, animated, voiced and scored the film
- **Review and revision:** checked test renders and turned the writer's requests into clear changes
- **Release:** set the credits, and published the film and its source for anyone to watch

### Skills on show

`Creative direction` `Art direction` `Character design notes` `Story editing` `Generative AI production` `Prompt writing` `Visual quality review` `Giving and relaying feedback` `Writer collaboration` `Credits and release` `Digital publishing`

### Tools behind the film

`Claude Code` `Blender` `Python` `FFmpeg` `Kokoro voices` `HTML video` `GitHub Pages`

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
