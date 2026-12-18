# Visual system and Fluent motion

## Design goals

The built-in `docs` preset keeps ZufyDocs's blue identity and code styling while using Fluent interaction principles: acrylic surfaces, solid state layers, subtle borders, soft elevation, clear focus rings, and short continuous easing.

## Surfaces and color

Light mode uses translucent white surfaces; dark mode uses deep blue-gray acrylic. The top bar and sidebar blur content behind them, while the reading canvas stays more opaque for legibility.

## State layers

Buttons, navigation links, action chips, and cards share flat state tokens instead of decorative gradients:

```css
--fluent-state-hover: #e6e6e6;
--fluent-state-pressed: #d6d6d6;
--fluent-state-selected: #b2d9ff;
--fluent-selected-fg: #000000;
--fluent-indicator: #0078d6;
```

Hover, pressed, and selected states map directly to ZufyUI `Theme::Light()` roles: `ControlHover`, `ControlPressed`, `Selection`, `Text`, and `Accent`. Dark mode uses the matching `Theme::Dark()` roles. List rows are 28px high with 4px button corners, selected text keeps the theme text color, and the indicator is a 3px capsule at 60% row height. The 30px search field uses `SurfaceAlt` and a soft border at rest, then blends smoothly to `Surface` and `Accent`. It has no browser-style outer focus ring. Its bottom state follows the TextBox clipping algorithm: a 2.5px Accent rounded stroke around an inset rectangle, clipped to the last 2.5px, so the full bottom edge and both lower corners become blue.

The list indicator keeps the `ListView` exponential form and uses web-tuned speed `18`: `1 - exp(-dt * 18)`. Navigation keeps its previous position in session storage and the next page chases the target with `requestAnimationFrame`; keyboard search selection shares this function. A non-accent `Button` uses `Control → ControlHover → ControlPressed`, 100ms EaseOutCubic, and no border. The `ComboBox` button and option hover use 80ms Fluent decelerate; popup and chevron use 110ms decelerate, with the popup attached to the button's left and lower edges.

## Easing

```css
--fluent-ease: cubic-bezier(.215, .61, .355, 1);
--fluent-fast: 80ms;
--fluent-normal: 140ms;
```

Color and border transitions use the fast duration. Layout and panel state transitions use the normal duration. Flyouts and the page canvas fade and scale from 99.5% to 100%. Hover states never translate upward.

## Focus and motion settings

Keyboard focus uses a 2px primary-color outline. The browser motion setting sets `data-site-motion="off"` and disables all site transitions, animations, and smooth scrolling. `prefers-reduced-motion` provides an independent system-level reduction.

The page outline uses a narrower 188px column, a 3px active indicator, and a header button that collapses the entire rail to 38px while remembering the choice. Branch folding remains independent. The version badge lives at the bottom of the sidebar instead of competing with breadcrumbs in the top bar.

