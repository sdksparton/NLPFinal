# Color in charts

Notes from the W3C WCAG 2.2 Understanding documents and the Datawrapper blog article "How to create a color palette for your data vis style guide" by Lisa Charlotte Muth. Read 2026-11-30. Lines marked "project guidance" are our own conclusions.

## Rule 1: never color alone

WCAG 2.2 Success Criterion 1.4.1 Use of Color (Level A):

"Color is not used as the only visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element."

Intent: "to ensure that all sighted users can access information that is conveyed by color differences... If the information is conveyed through color differences in an image (or other non-text format), the color may not be seen by users with color deficiencies."

For PixelPulse:

- Every sentiment color comes with the word: "Negative", "Neutral", "Positive".
- Stacked bar segments keep a fixed left-to-right order (negative, neutral, positive), so position carries the meaning too.
- A sentiment badge on a review card contains text or an icon with text, not just a colored dot.
- Links inside text are underlined, not only colored.

## Rule 2: contrast ratios

| What | Minimum | Source |
| --- | --- | --- |
| Normal text against its background | 4.5:1 | SC 1.4.3 Contrast (Minimum), AA |
| Large text (at least 18pt, or 14pt bold; about 24px, or 18.5px bold) | 3:1 | SC 1.4.3 |
| Parts of graphics needed to understand the content, and UI component boundaries | 3:1 against adjacent colors | SC 1.4.11 Non-text Contrast, AA |

SC 1.4.11 text: "The visual presentation of the following have a contrast ratio of at least 3:1 against adjacent color(s)": user interface components, and "Graphical Objects: Parts of graphics required to understand the content, except when a particular presentation of graphics is essential to the information being conveyed."

What the Understanding document says about charts:

- Line chart: the lines "should have 3:1 contrast against their background, but as there is little overlap with other lines they do not need to contrast with each other".
- Pie chart: "To understand the pie chart you have to discern each slice of the pie chart from the others." So touching slices need contrast with each other. A stacked bar has the same issue.
- Labels help: "If a graphic has text embedded or overlaid that conveys the same information (such as labels and values on a chart), it is not required to meet the contrast requirements."

No rounding: "4.499:1 would not meet the 4.5:1 threshold."

For PixelPulse:

1. Each bar color has 3:1 or better against the page background, in the light theme and in the dark theme.
2. Adjacent segments in a stacked bar get a thin gap in the background color (1 to 2 units). The gap does the separating, so the three colors do not need 3:1 against each other.
3. Text printed on a colored segment needs 4.5:1 against that segment. If it fails, put the label outside the bar.
4. Value labels and category labels are real text in the normal text color.

## Three palette types

Datawrapper:

- Categorical: "different hues. They will be used to tell categories apart".
- Sequential and diverging scales "won't be used to tell categories apart. You'll use them when you're creating visualizations where every value maps to a color on a gradient".
- Diverging: "They're basically two sequential scales glued together on their lightest colors."

Which one for what (project guidance):

| Data | Palette |
| --- | --- |
| Negative, neutral, positive (an ordered scale with a midpoint) | Diverging |
| One measure from low to high (review count) | One hue. Bar length already shows the value, so one color is enough. |
| Unordered groups (genres) | Do not color by genre. Use one color and labels. |

## A diverging palette for sentiment

Datawrapper on positive and negative: "If you want to use green and red, test how they look to colorblind readers. Quite a few companies use blue for positive and red for negative instead to get around colorblindness issues."

So the plan is blue for positive, an orange-red for negative, and gray for neutral. Datawrapper on gray: "Gray is the most important color in data visualization. You'll need it to show less important data, missing data, or context data."

Starting tokens (project guidance; verify before shipping):

```css
:root {
  --negative: #c2410c;  /* orange-red */
  --neutral:  #6b7280;  /* gray */
  --positive: #1d4ed8;  /* blue */
}
@media (prefers-color-scheme: dark) {
  :root {
    --negative: #fb923c;
    --neutral:  #9ca3af;
    --positive: #60a5fa;
  }
}
```

These hex values are a starting point. Their contrast ratios have not been measured. Before shipping:

1. Measure each color against the light and the dark background with a contrast checker (3:1 minimum for bars, 4.5:1 for any text in that color).
2. View the charts in a color blindness simulator.
3. Convert a screenshot to grayscale. Negative and positive may look similar in gray. That is acceptable only because labels and order also carry the meaning.

A five-step scale (very negative to very positive) would put lighter tints near the middle and darker shades at the ends, following the "glued together on their lightest colors" rule. Three steps are enough for this project.

## Background and theme

Datawrapper quotes the Financial Times on a tinted background: colors "always need to be darker than this already darker-than-white background." The same logic applies in reverse for dark mode: colors must be lighter than the dark background. That is why the dark theme has its own token values.

## Checking

Datawrapper: "Check your colors with a colorblind simulator - like the one we built into Datawrapper, Sim Daltonism for Mac, or Colour Simulations for Windows. Viz Palette also has a built-in colorblindness simulator."

## Rules of thumb (project guidance)

1. Three sentiment colors and one neutral gray. Nothing else in the charts.
2. The same meaning always gets the same color, on every chart and badge.
3. Color is the second signal. Text and position come first.
4. Gridlines and axes are light gray and thin. The data is the darkest thing in the chart.
5. Define colors once as CSS custom properties, and reference them from the SVG (`fill: var(--positive)`).

## Sources

- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.datawrapper.de/blog/colors-for-data-vis-style-guides
