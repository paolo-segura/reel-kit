"""python -m reelkit <command> [...]"""
import importlib
import sys

COMMANDS = {"sanitize": "reelkit.sanitize", "doctor": "reelkit.doctor", "fetch": "reelkit.fetch", "transcribe": "reelkit.transcribe", "voice": "reelkit.voice", "broll": "reelkit.broll", "music": "reelkit.music", "reel": "reelkit.pipeline", "approve": "reelkit.pipeline:main_approve", "checklist": "reelkit.checklist", "update": "reelkit.update", "sheet": "reelkit.frames", "open": "reelkit.osutil"}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in COMMANDS:
        print("usage: python -m reelkit <" + "|".join(COMMANDS) + "> [...]")
        return 2
    mod, _, fn = COMMANDS[argv[0]].partition(":")
    return getattr(importlib.import_module(mod), fn or "main")(argv[1:])


if __name__ == "__main__":
    sys.exit(main())
