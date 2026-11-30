"""Hashes for rendered context artifacts.

Kept separate from :mod:`verify` so the staleness primitives stay within the
project complexity budget.
"""

import hashlib
import logging
import pathlib
from typing import Any, Dict, Optional

from .verify import AI_CONTEXT, HASH_PREFIX, PROJECT_CONTEXT

logger = logging.getLogger(__name__)


def hash_artifact(path: pathlib.Path) -> Optional[str]:
    """Hash a rendered artifact, returning ``None`` when it cannot be read."""
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
    except OSError as e:  # pragma: no cover - unreadable artifact
        logger.warning("Could not hash %s: %s", path, e)
        return None
    return HASH_PREFIX + digest.hexdigest()


def artifact_report(
    project_path: pathlib.Path, recorded_meta: Optional[Dict[str, Any]]
) -> Optional[Dict[str, Dict[str, Any]]]:
    """Compare rendered artifacts with the hashes recorded at render time."""
    expected = (recorded_meta or {}).get("artifact_hashes")
    if not isinstance(expected, dict) or not expected:
        return None

    report: Dict[str, Dict[str, Any]] = {}
    for name in (AI_CONTEXT, PROJECT_CONTEXT):
        expected_hash = expected.get(name)
        if not expected_hash:
            continue
        actual_hash = hash_artifact(project_path / name)
        report[name] = {
            "expected": expected_hash,
            "actual": actual_hash,
            "fresh": actual_hash == expected_hash,
        }
    return report or None
