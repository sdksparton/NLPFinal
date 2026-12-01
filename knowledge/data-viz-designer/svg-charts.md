# Bar charts with inline SVG

Notes from the MDN SVG reference, read 2026-11-30. PixelPulse draws its charts by hand in inline SVG, with no chart library.

## viewBox

MDN: "The `viewBox` attribute defines the position and dimension, in user space, of an SVG viewport."

- The value is four numbers: `min-x`, `min-y`, `width`, and `height`. "`min-x` and `min-y` represent the smallest X and Y coordinates that the `viewBox` may have (the origin coordinates of the `viewBox`) and the `width` and `height` specify the `viewBox` size."
- "Values for `width` or `height` lower or equal to `0` disable rendering of the element."
- "When an SVG contains a `viewBox` attribute (often in combination with a `preserveAspectRatio` attribute), a transform stretches or resizes the SVG viewport to fit a particular container element."

What this gives us: pick a fixed coordinate system once (for example 600 by 240 units), draw everything in those units, and let CSS set the real size. The chart scales to any screen width with no JavaScript resize code.

```html
<svg viewBox="0 0 600 240" role="img" aria-labelledby="chart-title">
  ...
</svg>
```

```css
svg.chart { width: 100%; height: auto; }
```

SVG y coordinates grow downward. `y="0"` is the top.

## rect

MDN: "The `<rect>` SVG element is a basic SVG shape that draws rectangles, defined by their position, width, and height. The rectangles may have their corners rounded."

| Attribute | Value type | Default |
| --- | --- | --- |
| `x`, `y` | length or percentage | `0` |
| `width`, `height` | `auto`, length, or percentage | `auto` |
| `rx`, `ry` | `auto`, length, or percentage | `auto` |

```html
<svg viewBox="0 0 220 100" xmlns="http://www.w3.org/2000/svg">
  <rect width="100" height="100" />
  <rect x="120" width="100" height="100" rx="15" />
</svg>
```

## text

MDN: "The `<text>` SVG element draws a graphics element consisting of text."

- `x`, `y`: "The x coordinate of the starting point of the text baseline" (and the same for y). `y` is the baseline, not the top of the letters.
- `dx`, `dy`: shift the text from that position.
- "The `<text>` element does not wrap by default". Keep labels short, or truncate them.
- Color: "the color of the text is set with the fill property, the color property is for HTML only".

Alignment uses the `text-anchor` attribute (`start`, `middle`, `end`). It is not described on the MDN `<text>` page we read. It is a standard SVG attribute. Use `text-anchor="end"` to right-align category labels against the bars.

## title

MDN: "The `<title>` SVG element provides an accessible, short-text description of any SVG container element or graphics element." "Text in a `<title>` element is not rendered as part of the graphic, but browsers usually display it as a tooltip."

- "For backward compatibility with SVG 1.1, `<title>` elements should be the first child element of their parent."
- "If an element can be described by visible text, it is recommended to reference that text with an `aria-labelledby` attribute rather than using the `<title>` element."

## A horizontal bar chart

Layout in viewBox units: 600 wide. Labels take the first 150 units. Bars start at x = 160 and can be up to 380 long. The value label goes after the bar.

```html
<figure>
  <figcaption id="genre-title">Average sentiment by genre</figcaption>
  <svg class="chart" viewBox="0 0 600 120" role="img" aria-labelledby="genre-title">
    <g>
      <text x="150" y="27" text-anchor="end">RPG</text>
      <rect x="160" y="10" width="304" height="24" />
      <text x="470" y="27">0.80</text>
    </g>
    <g>
      <text x="150" y="67" text-anchor="end">Shooter</text>
      <rect x="160" y="50" width="190" height="24" />
      <text x="356" y="67">0.50</text>
    </g>
  </svg>
</figure>
```

The math, done in JavaScript from the JSON:

```js
const maxValue = 1;            // fixed domain: bars start at zero
const barMax = 380;
const rowHeight = 40;
rows.forEach((row, i) => {
  const y = 10 + i * rowHeight;
  const width = (row.value / maxValue) * barMax;
  // create <text> label, <rect x=160 y width height=24>, <text> value
});
svg.setAttribute("viewBox", `0 0 600 ${rows.length * rowHeight}`);
```

Create SVG elements with `document.createElementNS("http://www.w3.org/2000/svg", "rect")`. `document.createElement("rect")` makes an HTML element that does not draw. (This is DOM behavior, not from the pages listed below.)

## Rules for our charts (project guidance)

1. Bars start at zero. The Data Design Standards say bar charts "should always start at zero".
2. Leave a gap between bars: "Never omit the space between bars - otherwise the bar chart will appear to be a histogram."
3. Label every bar directly with its category and its value. No separate legend for a single series.
4. Bars with a meaning (negative, neutral, positive) use the tokens from `color.md`, plus a text label.
5. Text is real `<text>`, never an image, so it scales and can be selected.
6. Font size in viewBox units shrinks on small screens. If labels become too small on a phone, draw a narrower viewBox (for example 360 wide) for narrow layouts.
7. Each chart has a visible caption tied to it with `aria-labelledby`, and a data table or text summary nearby.
8. No animation under `prefers-reduced-motion: reduce`.

## Sources

- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/viewBox
- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/rect
- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/text
- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/title
- https://xdgov.github.io/data-design-standards/visualizations/bar-chart
