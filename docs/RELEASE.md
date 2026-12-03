# Release: Redstone Cortex launch

Demonstrated version: commit `87bf3de` (redstone neuron linked into the brain as its judgment detector, hidden unit P:Prefrontal; neuron hardware unchanged since the 10/10 run). Video, shot timings and docs: the commit after it.

## Files

- Video: `release/redstone_cortex.mp4`, published as the GitHub release `launch-video` (not in git: GitHub caps files at 100 MB). 51.3 s, 2560 x 1440, 60 FPS, H.264 + AAC, 201 MB, sha256 `68128bd5059d71b5...`. Fits X (under 512 MB and 140 s). The earlier math cut is kept as `release/redstone_cortex_math.mp4`.
- Cover: `docs/img/launch/cover.jpg`. Screenshots: `docs/img/launch/` (from the math cut).
- Camera paths: `video/shots.py`. Edit: `video/edit.py`. Replays: `clienttest/replay_recordings/neuron_link_fight3.mcpr` and `brain_takes.mcpr` (local).
- No visual effects: the footage is plain ReplayMod renders; only captions are added.
- Render settings: ReplayMod default rendering, MP4 custom bitrate 40 Mbps, 2560 x 1440, 60 FPS. Final encode: x264 CRF 17, AAC 192k.
- Audio: original track synthesized by `video/music.py` (Am-F-C-G pad, arpeggio, soft kick), no samples or third-party music. Placeholder; may be replaced in post.

## What the video shows

| Time | Caption | Content | Speed |
|---|---|---|---|
| 0 to 4.5 s | I built a brain in Minecraft. (small: Shaped from real human brain imaging data) | Upright brain, close-up | 1x |
| 4.5 to 8 s | And it responds to what you ask. | A player walks to the console | 1x |
| 8 to 12 s | Give it a question. | Close-up of the sign: "who would win in a fight jensen huang or elon musk?" | typing 1x, then held on the finished sign for about 2 s |
| 12 to 14.5 s | Then press RUN. | RUN pressed, its lamp lights | 0.33x |
| 14.5 to 17.5 s | Your words are converted into signals. | Input lamps light | 1x |
| 17.5 to 23 s | Those signals pass through a neural network, where a physical neuron calculates the strength of one type of signal. (small: 49,164 blocks · physical redstone computation) | The redstone neuron (the network's judgment detector) computing; the brain's clock is paused | 2x |
| 23 to 26.5 s | Its output feeds back into the network. (small: Real redstone arithmetic · footage accelerated 21×) | Same computation | time-lapse, about 21x |
| 26.5 to 35.3 s | The network compares the signals from all eight brain regions. The strongest wins. (small: Memory 3 · Judgment 7 · Vision 3) | The 8 comparator rails race under floating lamp-count tags: all 0, then Memory 3, Judgment 7, Vision 3; Memory drops to 0, then Vision; Judgment stays at 7 | 1x |
| 35.3 to 40.3 s | The winning signal travels along a physical redstone axon... (small: Judgment → Prefrontal cortex) | The winner's axon lane lights toward the brain | 1x |
| 40.3 to 46.3 s | ...and activates the corresponding cortex. (caption fades at 43.3 s, the lit region stays on screen with no text) | The prefrontal region lights | 1x |
| 46.3 to 51.3 s | Redstone Cortex. (small: A brain-inspired computer built in vanilla Minecraft) | Hero pull-back from the same run, prefrontal still lit | 1x |

All shots from 4.5 s to the end are one continuous run, fight take 3 in [video_link_take.txt](video_link_take.txt) (RUN at 07:52:43, neuron done at 07:55:14 with output 6, winner Prefrontal, outputs o = [6,0,0,0,0,2,2,0]). The player's walking, typing and button press were sent to the game client as keyboard input by `video/film_demo.py`; the recording player then teleported to the neuron and back. The sky was set to noon at the neuron and midnight at the brain, and weather was cleared. Before the take the neuron's output lamps were reset to 0000 by a real rainbow question (Visual). The shot of the output lamps changing to 0110 was cut from the edit: four lamps changing meant nothing to a viewer without context. Fight take 1 (06:13) gave the same result but its race tags were too small to read (scale 0.9); take 2 used scale 2.6. Take 3 was filmed after the prefrontal got denser lamps (dust on every plate row: 25.9% of its surface lights instead of 12.9%; anatomy check 8/8 regions, P99 at most 23.6 ms).

## X post

I built a brain in Minecraft. You write any question on a sign, press RUN, and a neural network decides which part of the brain it triggers. "Who would win in a fight, Jensen Huang or Elon Musk?" lands in the prefrontal cortex, the judgment area.

Part of that network is built entirely from redstone: one neuron, 49,164 blocks. It is the judgment detector. The brain stops and waits about two and a half minutes while it decides whether your question asks for an opinion. The other neurons run as Minecraft commands.

Then the brain areas race through real redstone comparators, and the winner's signal travels down a redstone wire to its region.

Code and test logs: github.com/devansh-gr/Minecraft_Brain

## Evidence

- Neuron, in game: 10/10 cases, identical to the redstone simulator (docs/hw_neuron_game.txt, docs/hw_neuron_sim.txt).
- Tick rate: 24/24 correct from 20 to 100 TPS; 144 s per evaluation at 20 TPS, 28.8 s at 100 (docs/hw_neuron_tps.md).
- Weight-change demo as filmed: docs/hw_demo_weight_change.txt.
- Brain: docs/TEST_REPORT_UPRIGHT.md.
- Neuron linked into the brain: 5/5 in-place self-test and 2/2 questions (docs/hw_brain_link.txt, docs/NOTEBOOK.md 17.s).

## Not claimed

- No full neural network in redstone. One of the brain's 24 neurons is redstone; the rest run as datapack commands.
- Commands carry the neuron's input in and read its output lamps back; they do not compute its result.
- Not a biological brain simulation.
