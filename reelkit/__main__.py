"""python -m reelkit <command> [...]"""
import importlib
import sys

COMMANDS = {"sanitize": "reelkit.sanitize", "doctor": "reelkit.doctor", "fetch": "reelkit.fetch", "transcribe": "reelkit.transcribe", "voice": "reelkit.voice", "broll": "reelkit.broll", "music": "reelkit.music"}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in COMMANDS:
        print("usage: python -m reelkit <" + "|".join(COMMANDS) + "> [...]")
        return 2
    return importlib.import_module(COMMANDS[argv[0]]).main(argv[1:])


if __name__ == "__main__":
    sys.exit(main())
