"""Semantic acceptance checks for the project's German PO/MO catalogue pairs."""

from pathlib import Path

import polib


def _entries(catalogue, path, errors, *, check_completeness=False):
    entries = {}
    for entry in catalogue:
        if entry.obsolete:
            continue
        identity = (entry.msgctxt, entry.msgid)
        label = f"{path}: {identity!r}"
        if identity in entries:
            errors.append(f"{label}: duplicate message identity")
        entries[identity] = (
            entry.msgid_plural,
            entry.msgstr,
            tuple(sorted(entry.msgstr_plural.items())),
        )
        if check_completeness:
            if entry.fuzzy:
                errors.append(f"{label}: active fuzzy translation")
            if entry.msgid_plural:
                if set(entry.msgstr_plural) != {0, 1}:
                    errors.append(f"{label}: German plural translation requires exactly slots 0 and 1")
                if not all(entry.msgstr_plural.values()):
                    errors.append(f"{label}: untranslated plural form")
            elif not entry.msgstr:
                errors.append(f"{label}: untranslated message")
    return entries


def catalogue_pair_errors(po_path, mo_path) -> list[str]:
    """Return diagnostics without changing either file; ignore only extraction dates.

    Contexts (including None), plural source IDs and every translated form remain
    significant. Flags have no MO representation, so fuzzy PO entries are rejected
    separately. Plural completeness is deliberately limited to German's two slots.
    """
    errors = []
    catalogues = []
    for path, parser in ((po_path, polib.pofile), (mo_path, polib.mofile)):
        path = Path(path)
        try:
            # polib also accepts literal PO text; never treat a missing path as text.
            if not path.is_file():
                errors.append(f"{path}: catalogue file is missing")
                continue
            catalogues.append(parser(str(path)))
        except Exception as error:
            # Keep parser/read failures at this boundary actionable for the CLI too.
            errors.append(f"{path}: cannot read catalogue: {error}")
    if errors:
        return errors

    po, mo = catalogues
    source = _entries(po, po_path, errors, check_completeness=True)
    compiled = _entries(mo, mo_path, errors)
    for identity in source.keys() | compiled.keys():
        if identity not in compiled:
            errors.append(f"{mo_path}: {identity!r}: missing compiled message")
        elif identity not in source:
            errors.append(f"{mo_path}: {identity!r}: unexpected compiled message")
        elif source[identity] != compiled[identity]:
            errors.append(f"{mo_path}: {identity!r}: compiled message differs from {po_path}")
    for key in po.metadata.keys() | mo.metadata.keys():
        if key != "POT-Creation-Date" and po.metadata.get(key) != mo.metadata.get(key):
            errors.append(f"{mo_path}: metadata {key!r} differs from {po_path}")
    return sorted(errors)
