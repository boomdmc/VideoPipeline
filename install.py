"""Copy the video-pipeline skill to where Codex, Antigravity or another agent looks for skills.

usage: python install.py codex|antigravity|all [--project <folder>] [--force]

  codex        ~/.agents/skills/video-pipeline
  antigravity  ~/.gemini/config/skills/video-pipeline
  --project    <folder>/.agents/skills/video-pipeline (both tools read it)
  --force      write over a copy that is already there

Claude users install the plugin instead (see README.md).
"""
import re
import shutil
import sys
from pathlib import Path

NAME = "video-pipeline"  # the skill standard wants lower case, and the folder named the same
SOURCE = Path(__file__).resolve().parent / "skills" / "VideoPipeline"
HOMES = {"codex": Path(".agents/skills"), "antigravity": Path(".gemini/config/skills")}


def install(target, force):
    if target.is_file():
        print(f"FAIL {target}: a file is in the way")
        return False
    if target.exists() and not force:
        print(f"SKIP {target}: already there (add --force to update it)")
        return False
    shutil.copytree(SOURCE, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    skill = target / "SKILL.md"
    text, n = re.subn(r"(?m)^name:.*$", f"name: {NAME}", skill.read_text(encoding="utf-8"), count=1)
    if n != 1:
        print(f"FAIL {skill}: no name line")
        return False
    skill.write_bytes(text.encode("utf-8"))
    print(f"OK {target}")
    return True


def main(argv):
    args, force, project = list(argv[1:]), False, None
    if "--force" in args:
        args.remove("--force")
        force = True
    if "--project" in args:
        i = args.index("--project")
        if i + 1 >= len(args) or not Path(args[i + 1]).is_dir():
            print("--project needs a folder that exists")
            return 2
        project = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1 or args[0] not in (*HOMES, "all"):
        print(__doc__)
        return 2
    if project:
        targets = [project / ".agents" / "skills" / NAME]
    else:
        targets = [Path.home() / HOMES[k] / NAME for k in (HOMES if args[0] == "all" else [args[0]])]
    done = [install(t, force) for t in targets]
    return 0 if all(done) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
