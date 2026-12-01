# Choosing a chart

Notes from the US government Data Design Standards (bar chart page) and two Datawrapper blog articles by Lisa Charlotte Muth. Read 2026-11-30. Lines marked "project guidance" are our own conclusions.

## Bar charts: the default for comparing categories

Data Design Standards, bar chart page:

- "Bar charts are best used to compare a single category of data or several. When comparing more than one category of data, the bars can be grouped together to created a grouped bar chart."
- "Bar charts use volume to demonstrate differences between each bar. Because of this, bar charts should always start at zero. When bar charts do not start at zero, it risks users misjudging the difference between data values."
- "Use independent categories of data."
- "Label each category of data."
- "When visualizing data between 0% and 100%, start tick marks at 0%."
- "Never omit the space between bars - otherwise the bar chart will appear to be a histogram."
- "Never use three dimensional (3D) graphics as they distort the visual calculation of volume."
- "Limit the number of bars or else a bar chart becomes difficult to understand."

Datawrapper, "A friendly guide to choosing a chart type":

- "Bar charts are perfect for these kinds of comparisons."
- "A 3% difference between two categories can be easy to spot in a bar chart, but practically invisible in a pie or donut."
- "A bar chart is often a safer pick for small screens than a column chart, since it grows vertically rather than horizontally."

Horizontal bars also leave room for long labels such as game titles and genres. Use horizontal bars as the default for PixelPulse. (Project guidance.)

## Column charts: for a few points in time

Datawrapper: "If you're working with just a few points in time (like 'wildfires in the past five years'), a column chart is usually a good fit."

Use vertical columns only when the x axis is time, for example reviews per year. Do not use them for genres.

## Stacked bars: parts of a whole across categories

Datawrapper:

- For subcategories over time, "the stacked column chart is the most obvious choice".
- "Stacked bar charts might be your best option. They're often used to visualize survey results... with multiple response options... and Likert scales".

The share of negative, neutral, and positive reviews per genre is exactly this kind of data. Use a 100% stacked horizontal bar per genre.

Limits (project guidance):

- Only the first and last segments sit on a common baseline. Middle segments are hard to compare between rows.
- Keep it to three segments, in a fixed order: negative, neutral, positive.
- Print the percentage inside each segment when it fits. Sort rows by the positive share.
- If the reader must compare one segment precisely across genres, use a plain bar chart of that one value.

Datawrapper names split bars as another good option for this kind of data: one small bar chart per category, side by side, each with its own baseline.

## Dot plots: many values in little space

Datawrapper: "Dot plots can help with that, too, especially when you've got more than just a couple of values per category to compare, and/or not much space for a chart."

Use a dot plot when:

- There are two or more values per category on the same scale, for example the average NLTK score and the average star rating (rescaled) for each genre.
- The values sit in a narrow range far from zero. Position, unlike bar length, does not need a zero baseline, so the axis can zoom in. (Project guidance. The zero rule in the standards is about bars.)

## Pie and donut charts

Datawrapper says these chart types state clearly: "We're not talking about absolute numbers here; we're showing percentages." They are weak at showing small differences (see the 3% quote above). PixelPulse uses none. A single stacked bar shows the same share and is easier to draw in SVG. (Project guidance.)

## Ordering categories (project guidance)

The sources we read do not give a sorting rule, so this is our convention:

| Category type | Order |
| --- | --- |
| No natural order (genre, platform, game title) | By value, largest first |
| Natural order (star rating 1 to 5; negative, neutral, positive; year) | Keep the natural order. Never sort by value. |
| Long tail | Top N, then one "Other" row at the bottom |

Keep the same order for the same categories in every chart on the page.

## Labeling directly

Datawrapper, "What to consider when using text in data visualizations", lists these rules as headings:

- "Label directly"
- "Repeat the units your data is measured in"
- "Move the axis ticks where they're needed"
- "Emphasize and explain with annotations"
- "Limit the number of font sizes in your visualization"
- "Don't center-align your text"
- "Don't make your readers turn their heads" (no rotated text)
- "Use straightforward phrasings"
- "Choose a suitable number format"

For PixelPulse:

1. Put the category name next to its bar and the value at the end of the bar. With values on the bars, an axis with tick numbers is often not needed.
2. No legend when labels can sit on the marks. For the stacked bars, label the three segments on the first row or directly above the chart.
3. Say the unit: "share of reviews (%)", "compound score (-1 to 1)".
4. Never rotate labels. If labels do not fit, switch to horizontal bars.
5. One number format per chart: whole percents, or two decimals for scores.
6. The title states the finding when there is one: "RPG reviews are the most positive", with a plain subtitle that describes the measure.

## Chart picks for PixelPulse (project guidance)

| Question | Chart |
| --- | --- |
| How many reviews are negative, neutral, positive overall? | Three bars, or one stacked bar, with counts and percents |
| How does sentiment differ by genre? | 100% stacked horizontal bars, sorted by positive share |
| What is the average score per genre? | Horizontal bars from zero, or a dot plot |
| Which words or entities appear most? | Horizontal bars, top 10, sorted by count |
| Does the NLTK score agree with the star rating? | Bars of the average score per star rating, in order 1 to 5 |
| Result of one user review | One labeled score bar from -1 to 1, with the label in words |

## Sources

- https://xdgov.github.io/data-design-standards/visualizations/bar-chart
- https://www.datawrapper.de/blog/chart-types-guide
- https://www.datawrapper.de/blog/text-in-data-visualizations
