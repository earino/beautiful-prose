# Follow the edit

Open [replay.html](../../../docs/replay.html) in a browser. The recording uses the native mixed-edit run from [the reader evaluation](../README.md). The page works offline. It starts paused, supports 0.5× to 8× and falls back to a flat diagram without WebGL 2. Selecting a stage seeks to the related event. **View original** pauses playback and keeps your place.

## What the recording contains

[The recording](../../../docs/recording.js) contains the elapsed milliseconds for 27 executions and four text snapshots. Time zero is the recorded start event. The terminal event arrived 45,831 milliseconds later. The graph groups fast script steps. The table under the player lists all of them. The animation uses the event timestamps to change the manuscript, node states and votes. The moving sheets illustrate routing. They do not measure transmission time. Brief script states can pass between frames.

The first snapshot is the director’s input. The others come from the outputs of `apply_craft` and the two visits to `apply_final`. The middle draft contains the deliberately planted problem. The original, mixed and repaired texts match [mixed.json](../mixed.json). This record stops at graph approval. It says nothing about a build or a manuscript release.

The original history contains private local metadata. Only the fictional texts, node names and relative times go into the replay. On the machine retaining this specific run, inspect a complete history with the installed Zeroshot CLI and pass it to the fixture-specific extractor.

```sh
zeroshot history "$RUN_ID" | python3 evaluation/reader/player/extract.py > /tmp/recording.js
cmp /tmp/recording.js docs/recording.js
```

The extractor checks the sequence and all four texts before writing. A new model run can return different edits and timing. Never publish raw history.

## Rebuild the scene

Edit [scene.js](scene.js) for rendering and [replay.js](../../../docs/replay.js) for timing and controls. The site serves a local Three.js bundle, with its [MIT license](../../../docs/assets/three-LICENSE.txt). No JavaScript packages are needed for the editing skill.

```sh
work=$(mktemp -d)
npm install --prefix "$work" --ignore-scripts --no-audit --no-fund three@0.187.0 esbuild@0.27.3
NODE_PATH="$work/node_modules" "$work/node_modules/.bin/esbuild" evaluation/reader/player/scene.js \
  --bundle --minify --format=iife --supported:template-literal=false --outfile=docs/assets/prose-scene.js
cp "$work/node_modules/three/LICENSE" docs/assets/three-LICENSE.txt
python3 evaluation/reader/replay.py
```
