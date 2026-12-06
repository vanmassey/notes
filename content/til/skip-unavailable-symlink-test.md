+++
title = "Skip a symlink test when link creation is unavailable"
date = "2026-12-06"
description = "Skip a filesystem link test when the current environment cannot create symlinks."
+++

When a test needs a symbolic link, create the link as test setup and skip only if the environment refuses that operation:

```python
try:
    link.symlink_to(target)
except (OSError, NotImplementedError) as error:
    pytest.skip(f"symlink creation is unavailable: {error}")
```

The behavior assertion still runs on platforms that support symlinks. Python documents [`Path.symlink_to()`](https://docs.python.org/3/library/pathlib.html#pathlib.Path.symlink_to) in `pathlib`.
