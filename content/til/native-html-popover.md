+++
title = "Open a native HTML popover without JavaScript"
date = "2026-12-06"
description = "Use popovertarget and the popover attribute for a browser-managed panel."
+++

A button can open a popover using only HTML. Give the panel an `id` and the `popover` attribute, then point a button at it with `popovertarget`:

```html
<button popovertarget="tip">Open the note</button>
<div id="tip" popover>A browser-managed panel.</div>
```

The browser handles toggling the panel, so a small disclosure does not need a JavaScript click handler.
