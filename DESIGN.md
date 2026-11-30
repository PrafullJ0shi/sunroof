# Design

sunroof answers one question for a household or a school: if we put solar panels on this
roof, how much electricity would they make each month, and how much grid CO2 would that
avoid? It should read like a clear utility bill, not a sales brochure.

## Principles

1. Every number has a source: PVGIS for sunlight and yield, CEA for the grid emission factor,
   or the user's own input. Assumptions are printed next to results.
2. Show the year as twelve months, because a monsoon July and a clear March are very
   different and people plan around that.
3. Show the cost of a bad orientation in plain percentages, since many roofs cannot face
   south.
4. One accent colour, used for the solar yield bars and the main figure.

## Tokens

| Role | Light | Dark | Use |
|---|---|---|---|
| paper | `#FAF9F6` | `#14161A` | background |
| ink | `#1B1D22` | `#ECEAE5` | text |
| muted | `#5B606B` | `#A2A6AF` | labels, assumptions |
| rule | `#DAD7CF` | `#2C2F36` | borders, chart grid |
| accent | `#B5651D` | `#E9A15B` | yield bars, headline number |

No gradients, shadows, glows or emoji.

## Type

- Display: **Young Serif** for the name and the headline figure.
- Text and numbers: **IBM Plex Sans** with tabular figures.
