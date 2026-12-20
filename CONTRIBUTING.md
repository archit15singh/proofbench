# Adding a task

Use a fresh identifier in suite.py. State whether the example is synthetic or adapted. For an adaptation, record a pinned source link, changes and attribution in NOTICE. Keep the theorem and assumptions fixed and put one HOLE in the proof body. Include an incorrect starter that the checker actually refuses and a reference expression in reference.json.

For a repair, include a previous version whose starter passes. Keep the theorem unchanged. Prefer dependency changes that require reasoning beyond omega. Explain which real maintenance change motivated the task.

Keep v1 results reproducible. For a changed task set, version the suite, update the expected counts and provide fresh submissions and results separately. Do not label old scores as results on a new dataset. Run the audit, unit tests, baseline and replay commands in the README before proposing changes. Report checker limits separately from proof refusals.
