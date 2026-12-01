"""Require every experimental navigation member in each wheel and sdist.

Usage: python scripts/check_navigation_dist.py dist/

Independent of Django and package imports; this inspects regular archive files only.
The source inventory test also checks this explicit manifest against delivered files.
"""

import sys
import tarfile
import zipfile
from pathlib import Path

REQUIRED_MEMBERS = {
    "crud_views_experimental/__init__.py",
    "crud_views_experimental/apps.py",
    "crud_views_experimental/locale/de/LC_MESSAGES/django.po",
    "crud_views_experimental/locale/de/LC_MESSAGES/django.mo",
    "crud_views_experimental/templatetags/__init__.py",
    "crud_views_experimental/navigation/__init__.py",
    "crud_views_experimental/navigation/_diagnostics.py",
    "crud_views_experimental/navigation/_identity.py",
    "crud_views_experimental/navigation/_integration.py",
    "crud_views_experimental/navigation/_render.py",
    "crud_views_experimental/navigation/_resolver.py",
    "crud_views_experimental/navigation/_routes.py",
    "crud_views_experimental/templatetags/crud_views_experimental_navigation.py",
    "crud_views_experimental/templates/crud_views_experimental/navigation/children.html",
    "crud_views_experimental/templates/crud_views_experimental/navigation/navbar.html",
    "crud_views_experimental/templates/crud_views_experimental/navigation/node_content.html",
    "crud_views_experimental/templates/crud_views_experimental/navigation/tree.html",
    "crud_views_experimental/static/crud_views_experimental/navigation/navigation.css",
    "crud_views_experimental/static/crud_views_experimental/navigation/tree.js",
}


def wheel_missing(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        present = {member.filename for member in archive.infolist() if not member.is_dir()}
    return sorted(REQUIRED_MEMBERS - present)


def sdist_missing(path: Path) -> list[str]:
    with tarfile.open(path) as archive:
        present = {member.name.split("/", 1)[-1] for member in archive.getmembers() if member.isfile()}
    return sorted(member for member in REQUIRED_MEMBERS if f"src/{member}" not in present)


def obsolete_members(path: Path) -> list[str]:
    """Reject former locations independently of the distribution allowlist."""
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            present = archive.namelist()
    else:
        with tarfile.open(path) as archive:
            present = [member.name.split("/", 1)[-1].removeprefix("src/") for member in archive.getmembers()]
    return sorted(
        name
        for name in present
        if name.startswith(
            (
                "crud_views/experimental/",
                "crud_views/templates/crud_views/experimental/",
                "crud_views/static/crud_views/experimental/",
            )
        )
        or name == "crud_views/templatetags/crud_views_experimental_navigation.py"
    )


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python scripts/check_navigation_dist.py dist/", file=sys.stderr)
        return 2
    directory = Path(argv[1])
    wheels, sdists = sorted(directory.glob("*.whl")), sorted(directory.glob("*.tar.gz"))
    if not wheels or not sdists:
        print(f"expected at least one sdist and one wheel in {directory}/", file=sys.stderr)
        return 1
    failed = False
    for path, check in [(path, sdist_missing) for path in sdists] + [(path, wheel_missing) for path in wheels]:
        try:
            missing = check(path)
            obsolete = obsolete_members(path)
        except (OSError, tarfile.TarError, zipfile.BadZipFile) as error:
            print(f"FAIL {path.name}: cannot read archive: {error}")
            failed = True
            continue
        if missing or obsolete:
            print(f"FAIL {path.name}: missing experimental navigation members: {', '.join(missing)}")
            if obsolete:
                print(f"FAIL {path.name}: obsolete experimental navigation members: {', '.join(obsolete)}")
            failed = True
        else:
            print(f"ok   {path.name}: all {len(REQUIRED_MEMBERS)} experimental navigation members")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
