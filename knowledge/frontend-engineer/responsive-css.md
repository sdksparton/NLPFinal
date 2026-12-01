# Responsive CSS

Notes from MDN Web Docs, read 2026-11-30. PixelPulse uses plain CSS with no framework.

## Grid: two-dimensional layout

From MDN "Basic concepts of grid layout":

- "We create a *grid container* by declaring `display: grid` or `display: inline-grid` on an element."
- "We define rows and columns on our grid with the `grid-template-rows` and `grid-template-columns` properties."
- "The `fr` unit represents a fraction of the available space in the grid container."
- "Large grids with many tracks can use the `repeat()` notation, to repeat all or a section of the list of grid tracks."
- Gutters "can be created using the `column-gap` and `row-gap` properties, or the shorthand `gap`."

```css
.wrapper {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-auto-rows: minmax(100px, auto);
  gap: 3px;
}
```

A card grid that needs no media query:

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));
  gap: 1rem;
}
```

Each column is at least 16rem wide, and the browser fits as many columns as the width allows. (`repeat()`, `minmax()`, and `fr` are on the page we read. The `auto-fit` keyword is standard grid syntax, but it is not covered on that page.)

## Flexbox: one-dimensional layout

From MDN "Basic concepts of flexbox":

- "When we describe flexbox as being one-dimensional we are describing the fact that flexbox deals with layout in one dimension at a time - either as a row or as a column."
- `flex-direction` sets the main axis: `row`, `row-reverse`, `column`, `column-reverse`. The cross axis runs perpendicular to it.
- `flex-wrap: wrap` lets items move to a new line when they do not fit.
- `flex` is the shorthand for `flex-grow`, `flex-shrink`, `flex-basis`, in that order.
- `justify-content` aligns items on the main axis. `align-items` aligns them on the cross axis.

```css
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}
```

When to use which:

| Need | Use |
| --- | --- |
| Page areas, card grids, anything with rows and columns | Grid |
| A row of buttons, a label next to a value, a header bar | Flexbox |

## clamp()

MDN: "The `clamp()` CSS function clamps a value within a range of values between a defined minimum bound and a maximum bound. The function takes three parameters: a minimum value, a preferred value, and a maximum allowed value."

`clamp(MIN, VAL, MAX)` is resolved as `max(MIN, min(VAL, MAX))`.

```css
h1 {
  font-size: clamp(1.5rem, 4vw, 3rem);
}
.page {
  width: min(100% - 2rem, 70rem);
  padding: clamp(1rem, 3vw, 2rem);
}
```

Accessibility note from MDN: "When `clamp()` is used for controlling text size, make sure that the maximum allowed value is a relative length unit that is no less than twice the minimum allowed value... This helps to ensure that text size can scale to at least 200% if the page is zoomed." Their example is `font-size: clamp(1rem, 2.5vw, 2rem);`. Use `rem` for the bounds, not `px`.

## Custom properties

From MDN "Using CSS custom properties":

```css
:root {
  --main-bg-color: brown;
}

.one {
  /* Red if --my-var is not defined */
  color: var(--my-var, red);
}
```

- A custom property defined with `--` "always inherits the value of its parent."
- "Custom property names are case sensitive - `--my-color` will be treated as a separate custom property to `--My-color`."

From JavaScript:

```js
// get variable from wherever
getComputedStyle(element).getPropertyValue("--my-var");

// set variable on inline style
element.style.setProperty("--my-var", jsVar + 4);
```

For PixelPulse, define every color once as a token:

```css
:root {
  --bg: #ffffff;
  --text: #1a1a1a;
  --muted: #5c5c5c;
  --surface: #f4f4f6;
  --positive: #1b6ec2;
  --neutral: #6b6b6b;
  --negative: #c2410c;
  --focus: #1b6ec2;
}
```

The hex values are placeholders. The data-viz designer owns the palette and checks the contrast. Charts read the same tokens (`fill: var(--positive)`), so the page and the charts change theme together.

## prefers-color-scheme

MDN: the media feature "is used to detect if a user has requested light or dark color themes." Values: `light` and `dark`.

```css
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #121214;
    --text: #f2f2f2;
    --muted: #b0b0b0;
    --surface: #1e1e22;
  }
}
```

- Only the token values change. No component rule is repeated.
- Add `color-scheme: light dark;` on `:root`, so form controls and scrollbars follow the theme. (The `color-scheme` property is mentioned on the MDN page.)
- Check the contrast again in dark mode. A color that passes on white can fail on near-black.

## Base rules for this site

```css
*, *::before, *::after { box-sizing: border-box; }
html { color-scheme: light dark; }
body {
  margin: 0;
  font-family: system-ui, sans-serif;
  line-height: 1.5;
  background: var(--bg);
  color: var(--text);
}
img, svg { max-width: 100%; height: auto; }
```

- `<meta name="viewport" content="width=device-width, initial-scale=1">` in the HTML head.
- Start with the narrow layout and let grid and `clamp()` handle growth. Add a media query only where needed.
- No horizontal scrolling at 320px width. Inline SVG charts with a `viewBox` scale by themselves.

## Sources

- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Basic_concepts
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Basic_concepts
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/clamp
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascading_variables/Using_custom_properties
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-color-scheme
