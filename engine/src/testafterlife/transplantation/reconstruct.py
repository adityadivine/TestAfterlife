"""Immutable historical test reconstruction directly from exact Git commits."""

from __future__ import annotations

import ast
from pathlib import Path, PurePosixPath

from pydantic import BaseModel, Field

from testafterlife.contracts.models import sha256_digest
from testafterlife.history.service import get_file_at_revision


class ReconstructedFile(BaseModel):
    path: str
    content: str
    content_digest: str
    role: str  # "test" | "fixture" | "helper" | "snapshot"


class ReconstructionArtifact(BaseModel):
    id: str
    repository_id: str
    source_revision: str
    test_file_path: str
    files: list[ReconstructedFile] = Field(default_factory=list)
    missing_components: list[str] = Field(default_factory=list)
    incomplete: bool = False
    license_note: str = (
        "Recovered historical code retains its source repository license and is not "
        "relicensed under TestAfterlife's MIT License."
    )
    artifact_digest: str = ""

    def seal(self) -> ReconstructionArtifact:
        joined = "|".join(
            f"{f.path}:{f.content_digest}" for f in sorted(self.files, key=lambda x: x.path)
        )
        self.artifact_digest = sha256_digest(f"{self.source_revision}:{joined}")
        return self


def _python_local_imports(source: str) -> list[str]:
    """Extract candidate module paths referenced by top-level Python imports."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    candidates: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            mod_path = node.module.replace(".", "/")
            candidates.append(f"{mod_path}.py")
            candidates.append(f"src/{mod_path}.py")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                mod_path = alias.name.replace(".", "/")
                candidates.append(f"{mod_path}.py")
                candidates.append(f"src/{mod_path}.py")
    return list(dict.fromkeys(candidates))


def reconstruct_test_artifact(
    repo_path: Path | str,
    *,
    repository_id: str,
    source_revision: str,
    test_file_path: str,
    required_helpers: list[str] | None = None,
) -> ReconstructionArtifact:
    """Recover a historical test file and its reachable local fixtures/helpers."""
    files: list[ReconstructedFile] = []
    missing: list[str] = []
    seen_paths: set[str] = set()

    test_src = get_file_at_revision(repo_path, source_revision, test_file_path)
    if test_src is None:
        return ReconstructionArtifact(
            id=sha256_digest(f"rec:{repository_id}:{source_revision}:{test_file_path}")[:23],
            repository_id=repository_id,
            source_revision=source_revision,
            test_file_path=test_file_path,
            missing_components=[test_file_path],
            incomplete=True,
        ).seal()

    files.append(
        ReconstructedFile(
            path=test_file_path,
            content=test_src,
            content_digest=sha256_digest(test_src),
            role="test",
        )
    )
    seen_paths.add(test_file_path)

    # Check for conftest.py in test directory for Python tests.
    parent = PurePosixPath(test_file_path).parent
    if test_file_path.endswith(".py"):
        conftest_path = (parent / "conftest.py").as_posix()
        if conftest_path not in seen_paths:
            cf_src = get_file_at_revision(repo_path, source_revision, conftest_path)
            if cf_src is not None:
                files.append(
                    ReconstructedFile(
                        path=conftest_path,
                        content=cf_src,
                        content_digest=sha256_digest(cf_src),
                        role="fixture",
                    )
                )
                seen_paths.add(conftest_path)

        # Probe local imports (only those that exist in repo are added).
        for cand_path in _python_local_imports(test_src):
            if cand_path in seen_paths:
                continue
            helper_src = get_file_at_revision(repo_path, source_revision, cand_path)
            if helper_src is not None:
                files.append(
                    ReconstructedFile(
                        path=cand_path,
                        content=helper_src,
                        content_digest=sha256_digest(helper_src),
                        role="helper",
                    )
                )
                seen_paths.add(cand_path)

    # Explicitly requested helpers/fixtures that are missing mark reconstruction incomplete.
    for req in required_helpers or []:
        if req in seen_paths:
            continue
        req_src = get_file_at_revision(repo_path, source_revision, req)
        if req_src is None:
            missing.append(req)
        else:
            files.append(
                ReconstructedFile(
                    path=req,
                    content=req_src,
                    content_digest=sha256_digest(req_src),
                    role="helper",
                )
            )
            seen_paths.add(req)

    return ReconstructionArtifact(
        id=sha256_digest(f"rec:{repository_id}:{source_revision}:{test_file_path}")[:23],
        repository_id=repository_id,
        source_revision=source_revision,
        test_file_path=test_file_path,
        files=files,
        missing_components=missing,
        incomplete=bool(missing),
    ).seal()
