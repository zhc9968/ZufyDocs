# Visual system and Fluent motion

## Design goals

The built-in `docs` preset keeps md2html's blue identity and code styling while using Fluent interaction principles: acrylic surfaces, solid state layers, subtle borders, soft elevation, clear focus rings, and short continuous easing.

## Surfaces and color

Light mode uses translucent white surfaces; dark mode uses deep blue-gray acrylic. The top bar and sidebar blur content behind them, while the reading canvas stays more opaque for legibility.

## Gradient hover states

Buttons, navigation links, action chips, and cards share flat state tokens instead of decorative gradients:

```css
--fluent-state-hover: #eef5fa;
--fluent-state-pressed: #e3eff7;
--fluent-state-selected: #dceefa;
--fluent-selected-fg: #1f6fa8;
--fluent-indicator: #3498db;
```

Hover, pressed, and selected states use their token and transition the color smoothly. Selected navigation and outline entries use a 3px indicator bar rather than movement or shadow.

## Easing

```css
--fluent-ease: cubic-bezier(.1, .9, .2, 1);
--fluent-fast: 140ms;
--fluent-normal: 200ms;
```

Color and border transitions use the fast duration. Layout and panel state transitions use the normal duration. Flyouts and the page canvas fade and scale from 99.5% to 100%. Hover states never translate upward.

## Focus and motion settings

Keyboard focus uses a 2px primary-color outline. The browser motion setting sets `data-site-motion="off"` and disables all site transitions, animations, and smooth scrolling. `prefers-reduced-motion` provides an independent system-level reduction.

The page outline uses a narrower 188px column, a 3px active indicator, and a header button that collapses the entire rail to 38px while remembering the choice. Branch folding remains independent. The version badge lives at the bottom of the sidebar instead of competing with breadcrumbs in the top bar.

