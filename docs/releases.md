# Versions and releases

The library release is 2.6.1, following the documented 2.0.0 baseline. The optional Harness runtime has its own `harness.__version__` (1.1.1), and checkpoint `schema_version` is an independent persistence contract. These numbers describe different artifacts; do not bump the state schema for a documentation or evaluator patch. No GitHub releases or tags were present during the 2026-11-30 audit.

Until a maintainer approves a release, install an exact reviewed commit. A changelog heading or historical release-candidate manifest is not a published, validated release.

For future library releases, use semantic versioning:

- Patch: compatible fixes to instructions, evaluation or documentation.
- Minor: compatible new capabilities or optional workflows.
- Major: incompatible installation, instruction or public contract changes requiring migration.

A larger instruction file is not automatically a new capability. Release notes must distinguish structural checks, actual provider behavior, unexecuted checks and rejected experiments.

## Manual maintainer checklist

1. Select a reviewed commit and confirm the PR includes no unrelated work, private data or unsafe commit metadata.
2. Run validator, tests, adapter/install checks and diff checks. Record skips, OS/runtime versions and the exact commit; inspect relevant CI results.
3. For a behavior change, include reproductions and comparative evidence with frozen fixtures and known provider settings. Unavailable environments remain unverified.
4. Review changelog, license/source notices, supported compatibility and rollback. Update the intended release version only for its artifact; retain schema compatibility.
5. Obtain explicit approval before creating/pushing a tag or publishing a GitHub release. Neither PR creation nor green CI grants that authorization.
6. Publish concise notes with pinned install source, changes, tested scope, known limitations and rollback to the preceding reviewed commit. Preserve existing tags/history.

No automatic release workflow, deployment or tag creation is introduced by this policy. Future release automation must have a separate need, design and authorization.
