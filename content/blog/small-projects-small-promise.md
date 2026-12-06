+++
title = "Small projects need a small promise"
date = "2026-12-06"
description = "The three checks I use to keep a first version focused and easy to trust."
+++

When I start a project, I try to make its promise small enough to explain in one sentence. That gives me a useful test for every feature idea: does it help with that one problem, or should it wait?

I also want the README to let someone understand the purpose and try the project quickly. A short example and an honest note about limits usually do more work than a long feature list.

Finally, I add tests for the core behavior and the failures that matter. For GitHub projects, those tests run on pushes and pull requests, so a small change does not quietly break the useful part.

That checklist is how I’m trying to build this collection: one clear idea, readable instructions and tests you can run.
