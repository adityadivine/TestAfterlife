"""Static compatibility analysis comparing reconstructed tests to a target revision."""

from __future__ import annotations

import ast
from pathlib import Path

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import CompatibilityStatus, EpistemicClass
from testafterlife.history.service import get_file_at_revision, list_files_at_revision
from testafterlife.transplantation.reconstruct import ReconstructionArtifact


class CompatibilityReport(BaseModel):
    artifact_id: str
    target_revision: str
    status: CompatibilityStatus
    epistemic_class: EpistemicClass = EpistemicClass.STATIC_INFERENCE
    missing_modules: list[str] = Field(default_factory=list)
    missing_symbols: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


def _defined_symbols(python_source: str) -> set[str]:
    try:
        tree = ast.parse(python_source)
    except SyntaxError:
        return set()
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
    return names


def analyze_compatibility(
    repo_path: Path | str,
    artifact: ReconstructionArtifact,
    target_revision: str,
) -> CompatibilityReport:
    """Statically check whether imported local helpers/symbols exist in target_revision."""
    if artifact.incomplete:
        return CompatibilityReport(
            artifact_id=artifact.id,
            target_revision=target_revision,
            status=CompatibilityStatus.SOURCE_INCOMPLETE,
            missing_modules=list(artifact.missing_components),
            notes=["Historical reconstruction is missing required components."],
        )

    target_files = set(list_files_at_revision(repo_path, target_revision))
    missing_modules: list[str] = []
    missing_symbols: list[str] = []

    for rec_file in artifact.files:
        if rec_file.role != "helper":
            continue
        if rec_file.path not in target_files:
            missing_modules.append(rec_file.path)
            continue
        old_syms = _defined_symbols(rec_file.content)
        target_src = get_file_at_revision(repo_path, target_revision, rec_file.path)
        new_syms = _defined_symbols(target_src or "")
        for sym in sorted(old_syms - new_syms):
            missing_symbols.append(f"{rec_file.path}::{sym}")

    if missing_modules:
        return CompatibilityReport(
            artifact_id=artifact.id,
            target_revision=target_revision,
            status=CompatibilityStatus.MISSING_DEPENDENCIES,
            missing_modules=missing_modules,
            missing_symbols=missing_symbols,
            notes=["Helper/production module is absent in the target revision."],
        )
    if missing_symbols:
        return CompatibilityReport(
            artifact_id=artifact.id,
            target_revision=target_revision,
            status=CompatibilityStatus.TARGET_API_REMOVED,
            missing_symbols=missing_symbols,
            notes=["One or more historical symbols are no longer defined in target module."],
        )

    return CompatibilityReport(
        artifact_id=artifact.id,
        target_revision=target_revision,
        status=CompatibilityStatus.COMPATIBLE,
        notes=["Static check found required helper modules and symbols; not proof of execution."],
    )
