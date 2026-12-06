+++
title = "Use RbConfig.ruby to test a Ruby command"
date = "2026-12-06"
description = "Run a command-line integration test with the same Ruby interpreter as the test suite."
+++

When a Ruby test launches a command-line program, use `RbConfig.ruby` instead of relying on a `ruby` command being on `PATH`:

```ruby
require "open3"
require "rbconfig"

output, status = Open3.capture2e(
  RbConfig.ruby,
  "exe/my-command",
  stdin_data: "input\n"
)
```

The child process then uses the interpreter that is running the test suite. This is useful across shells and platforms.
