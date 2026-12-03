import subprocess
from pathlib import Path

import pytest

from reelkit import update


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repos(tmp_path):
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    author = tmp_path / "author"
    subprocess.run(["git", "clone", "-q", str(origin), str(author)], check=True)
    for r in (author,):
        git(r, "config", "user.email", "t@example.com"); git(r, "config", "user.name", "t")
    (author / ".gitignore").write_text("my-studio/\n")
    (author / "CLAUDE.md").write_text("v1\n")
    git(author, "add", "-A"); git(author, "commit", "-qm", "v1"); git(author, "push", "-q", "origin", "HEAD:main")
    user = tmp_path / "user"
    subprocess.run(["git", "clone", "-q", str(origin), str(user)], check=True)
    git(user, "config", "user.email", "u@example.com"); git(user, "config", "user.name", "u")
    return author, user


def publish(author, text):
    (author / "CLAUDE.md").write_text(text)
    git(author, "commit", "-qam", text.strip()); git(author, "push", "-q", "origin", "HEAD:main")


def test_update_pulls_new_commit(repos):
    author, user = repos
    publish(author, "v2\n")
    r = update.update(user)
    assert r.ok and (user / "CLAUDE.md").read_text() == "v2\n" and "CLAUDE.md" in r.changed_files


def test_update_refuses_dirty_tracked_file(repos):
    author, user = repos
    publish(author, "v2\n")
    (user / "CLAUDE.md").write_text("my edit\n")
    r = update.update(user)
    assert not r.ok and "CLAUDE.md" in r.message and "preferences.md" in r.message
    assert (user / "CLAUDE.md").read_text() == "my edit\n"


def test_update_ignores_my_studio_changes(repos):
    author, user = repos
    publish(author, "v2\n")
    (user / "my-studio").mkdir()
    (user / "my-studio/profile.md").write_text("mine\n")
    r = update.update(user)
    assert r.ok and (user / "my-studio/profile.md").read_text() == "mine\n"


def test_update_already_current(repos):
    _, user = repos
    r = update.update(user)
    assert r.ok and r.changed_files == [] and "up to date" in r.message.lower()
