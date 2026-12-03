import subprocess

from reelkit.sanitize import scan

# Fake private values: the real list lives only in the gitignored .sanitize-private on the owner's machine.
HOME = "/Us" + "ers/"  # split so this file does not trip its own scan
PRIVATE = "voice_id\tzzVOICEzz\nprivate\t\\bAcmeCity\\b|\\bJane Owner\\b\n"


def tree(tmp_path, files):
    for name, body in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(body, bytes):
            p.write_bytes(body)
        else:
            p.write_text(body)
    return tmp_path


def rules(findings):
    return {f.rule for f in findings}


def test_flags_private_patterns_from_local_file(tmp_path):
    t = tree(tmp_path, {".sanitize-private": PRIVATE, "a.py": 'V = "zzVOICEzz"\n', "b.md": "made in AcmeCity\n"})
    found = scan(t)
    assert {(f.path, f.rule) for f in found} == {("a.py", "voice_id"), ("b.md", "private")}


def test_private_file_itself_not_reported(tmp_path):
    assert scan(tree(tmp_path, {".sanitize-private": PRIVATE})) == []


def test_flags_any_home_path(tmp_path):
    assert "home_path" in rules(scan(tree(tmp_path, {"a.md": "see " + HOME + "someone/clips\n"})))


def test_flags_eleven_key(tmp_path):
    key = "sk_" + "ab12" * 10
    assert "api_key" in rules(scan(tree(tmp_path, {"a.py": f'K = "{key}"\n'})))


def test_flags_media_file(tmp_path):
    assert "media" in rules(scan(tree(tmp_path, {"clips/a.mp4": b"\x00\x00"})))


def test_ignores_my_studio(tmp_path):
    t = tree(tmp_path, {".sanitize-private": PRIVATE, "my-studio/profile.md": "AcmeCity zzVOICEzz " + HOME + "x/y"})
    assert scan(t) == []


def test_allowlist_skips_exact_line(tmp_path):
    t = tree(tmp_path, {".sanitize-private": PRIVATE, "rules/k.md": "Never say AcmeCity twice.\n",
                        ".sanitize-allow": "Never say AcmeCity twice.\n"})
    assert scan(t) == []


def test_clean_tree_passes(tmp_path):
    assert scan(tree(tmp_path, {"a.py": "print('hello')\n", "fonts/x.ttf": b"\x00"})) == []


def test_respects_gitignore_in_git_repo(tmp_path):
    t = tree(tmp_path, {".gitignore": "notes/\n", "notes/plan.md": HOME + "x/y\n", "a.py": "x = 1\n"})
    subprocess.run(["git", "init", "-q", str(t)], check=True)
    assert scan(t) == []
