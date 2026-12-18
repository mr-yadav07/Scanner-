import importlib.util
from pathlib import Path

HELPER = Path(__file__).resolve().parents[2] / ".github" / "scripts" / "ai_autofix.py"
SPEC = importlib.util.spec_from_file_location("ai_autofix", HELPER)
ai_autofix = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(ai_autofix)


def make_patch(old_path="backend/app/main.py", new_path=None):
    new_path = new_path or old_path
    return (
        f"diff --git a/{old_path} b/{new_path}\n"
        "index 1111111..2222222 100644\n"
        f"--- a/{old_path}\n"
        f"+++ b/{new_path}\n"
        "@@ -1 +1 @@\n"
        "-before\n"
        "+after\n"
    )


def test_autofix_accepts_source_patch():
    ai_autofix.validate_patch(make_patch())


def test_autofix_rejects_workflow_and_secret_files():
    import pytest

    with pytest.raises(ValueError):
        ai_autofix.validate_patch(make_patch(".github/workflows/ci.yml"))


def test_autofix_rejects_mismatched_old_and_new_paths():
    import pytest

    with pytest.raises(ValueError):
        ai_autofix.validate_patch(make_patch("backend/app/main.py", "app/src/main/Allowed.kt"))


def test_autofix_rejects_path_traversal():
    import pytest

    with pytest.raises(ValueError):
        ai_autofix.validate_patch(make_patch("backend/app/../../.github/workflows/ci.yml"))
