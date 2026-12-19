# breeze-bootanimation

Breeze OS boot animation: a 1280x720 / 30 fps typographic **BREEZE OS** wordmark with a
soft breathing blue glow, fade-in `part0` and infinitely looping `part1`, plus a subtle
"STARTING BREEZE OS" caption and traveling progress dot.

- Source of truth: `generate_bootanimation.py` (ImageMagick 7 + DejaVu Sans).
- Output: `bootanimation.zip` (ignored by git; ~4.1 MB stored ZIP). Generate with:

      cd device/breeze/bootanimation && python3 generate_bootanimation.py

- Integrated through Lineage's `TARGET_BOOTANIMATION` hook in `device/brcm/rpi5/BoardConfig.mk`,
  which installs it to `/product/media/bootanimation.zip` (and the `bootanimation-dark.zip`
  symlink). The existing ATV/Lineage bootanimation is replaced.
- Logo choice: default typographic wordmark (no external logo supplied). To swap in a
  different logo later, edit the ImageMagick draw/annotate commands in the generator
  and rerun it; no launcher changes are needed.
