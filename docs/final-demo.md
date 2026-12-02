# Final demo: one renter, two apartments

**Current video:** [final deck and synchronized script](final/README.md), **5:07.4 including the approximately 34-second demo at 4:04.4–4:38.0**. Use scene/slide 11. The edited app captures use short crossfades and a three-step guide, with Maya in a reserved corner. Text scripts reflect the latest narration; PPTX notes retain the earlier edit. The fuller walkthrough below is reference material, not additional video time.

Use the [public HomePulse app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/).
This is a **demonstration scenario**, not a real user study. Numbers below refer to
the November 29 snapshot with EIA observations through September 2026.

**Decision:** a renter is comparing two Massachusetts apartments and wants an early
electricity-use comparison before having either home's bill history.

| What to show | What to explain |
|---|---|
| Open **Compare two homes**. Choose **December 2026**. Both profiles: Massachusetts, apartment building with **5+ apartments**. Set A to **1,000 sq ft**, B to **1,800 sq ft**. | “I enter the size of each apartment, not the whole building. The app uses the same month and state forecast for both.” |
| A is approximately **429 kWh**, B **519 kWh**, difference approximately **91 kWh**. | “These are monthly planning scenarios. The difference is not guaranteed savings or the isolated effect of floor area.” |
| Read both support trails. A expands **17 Massachusetts → 149 Northeast** homes. B expands **4 Massachusetts → 21 Northeast → 91 U.S.** homes. | “The survey has little support for these profiles within Massachusetts. The app shows when it broadens the comparison. These two estimates use different reference groups, so I would treat the comparison cautiously.” |
| Expand **Annual accuracy evidence** for the apartment type. | “For this building category, the supported historical annual check had average error of about **2,513 kWh/year**, versus **4,216** for a simple regional median. This does not tell us the error for this apartment in December.” |
| Open **Estimate**. Set Massachusetts, December 2026, 5+ apartment building, 1,000 sq ft. Expand **See the calculation & matching evidence**. | “The seasonal forecast is about **1,768,520 MWh**. After converting units and dividing by **2,914,008 accounts**, that is about **607 kWh per account**. Applying the survey profile factor of **0.7066** gives about **429 kWh**.” |
| Show **How it works**, the source date and method. | “The seasonal average is the public default because it had lower historical error than XGBoost overall. We also checked the unchanged September predictions against newly available observations. Results vary by state.” |
| Return to the comparison and download its JSON report. Optionally set A's area to 100 to show rejection, then restore 1,000. | “The report preserves inputs, source date, method, survey support and limitations. Invalid or unsupported inputs do not produce a comparison.” |

Allow about 90 seconds for this complete walkthrough, or use the first four rows as
a shorter live demo. Do not rush through the supporting evidence just to add features.

## Technical evidence to show alongside the demo

1. [State forecast evaluation](../reports/state-forecast-evaluation-20261129/report.md): historical and
   September error comparisons by state. Seasonal is selected consistently, not
   switched per state after seeing test outcomes.
2. [Refresh receipt](../reports/state-forecast-evaluation-20261129/refresh-receipt.json): real
   EIA workbook download, 10,251 checked rows, 153 October–December forecasts,
   retained previous snapshot and unchanged RECS profiles.
3. [Annual household audit](../reports/annual-household-evaluation-20261129/report.md):
   held-out IDs, development-only factors, named baselines and larger apartment misses.

**Evidence status:** the completed [Raleigh billing-period study](../reports/raleigh-billing-evaluation-20261129/report.md) provides actual household bills but does not establish nationwide monthly accuracy or validated uncertainty. No prospective-user study was conducted. Annual errors cannot be divided by twelve to create a monthly accuracy range.


Use the [final script](final/HomePulse_Final_5_Minute_Script.txt) for the current 13-scene video. The Google Vids edit is private until exported or shared. No prospective-user study is claimed.
