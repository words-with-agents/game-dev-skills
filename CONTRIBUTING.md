# Adding a game development skill

Choose a recurring problem that an agent can reproduce and verify. Keep the skill portable across projects or state the engine and version it requires.

1. Create `skills/<name>/SKILL.md`. Use a short lowercase name with hyphens. Put `name` and a one-line `description` in YAML frontmatter. Describe the symptoms or tasks that should trigger the skill.
2. Keep the workflow in that folder. Put deeper guidance in `references/`, executable tools in `scripts/` and reusable examples in `assets/`. Use relative paths. An installation might contain only that one folder.
3. Add a short guide under `docs/<name>/README.md`. Show an agent prompt, one passing case, one deliberate failure and the limits of the method. List any optional dependencies and use original or appropriately licensed assets.
4. Put regression tests in `tests/<name>/`. The collection runner discovers standard-library `test_*.py` files. Document separate engine or runtime tests in the skill guide. Keep private captures, local machine paths and credentials out of commits.
5. Link the skill and its guide in both root catalogs. Run `python scripts/check_repo.py` from the root, run any affected integration tests, and try the instructions from a copy of the skill outside this repository.

For a visual change, show the same camera and action before and after the edit. For a numerical check, include a case that would expose a false positive, such as a rigid change of coordinate frame.
