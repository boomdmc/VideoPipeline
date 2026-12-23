# Engine playbook: cpp-3d-styles (C++ films)

Repo: https://github.com/petergpt/cpp-3d-styles (MIT). Checked on 2026-12-23 by reading its files and running its style lookup, not by building a film. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- **Needs:** Bash, Python 3, `clang++` with C++20, FFmpeg with libx264, and ffprobe. Check at stage 0 (`command -v clang++`). If anything is missing, say so in the engine question and ask before installing it.
- **Skill:** use the installed `code-to-video-cpp` skill. If it is not installed, ask before cloning the repo (about 48 MB). Run its scripts from the skill folder with `python -X utf8 scripts/styles.py` (a Windows console without UTF-8 crashes).
- **Start from a study:** `show <n>` for the recipe, `code <n>` for what to keep or change, `extract <n> <folder>` for an editable copy. Read the extracted source and `run.sh` before running them. Carry the technique to the new subject; never ship the sample scene as is.
- **Size and length:** the samples are six seconds, 24 fps, 1024 x 576. For delivery render with `tools/print_study.py --width 1920` (width divisible by 32, height follows 16:9) with `--frames` and `--output`, after moving the scene timing in the C++ to the scene's voice length. A new scene file uses `--solo`. Brief format is then 16:9 at 24 fps. 9:16 is not supported by this tool.
- **Scenes:** one build folder per scene, one MP4 per scene. Prove the hardest beat in motion (`--preview <frames>`) before the full render. Rendering is on the CPU: time one second of footage first and report the estimate.
- **Text and sound:** the studies are silent. Add captions and on-screen labels at stage 8 with ffmpeg unless the scene code draws them. Voice and sound follow the pipeline.
- **Licence:** MIT covers code, recipes and original films, with the notice kept when copies are distributed; OpenAI's and Apple's footage and audio are excluded. Record the study number and repo commit in `licence.md`.
- The repo's review step asks for another vendor's model. This pipeline's QA replaces it.
