+++
title = "Use details and summary for a disclosure"
date = "2026-12-06"
description = "The browser supplies an expandable section and keyboard behavior."
+++

`<details>` and `<summary>` make an expandable section without scripting:

```html
<details>
  <summary>Why use native details?</summary>
  <p>The browser provides the toggle and expanded state.</p>
</details>
```

Put the visible label in `<summary>` and the extra information inside `<details>`. The browser exposes the expanded state to assistive technology.
