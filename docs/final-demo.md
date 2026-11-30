# Final demo: one renter, two apartments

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

1. [John's review](../reports/john-final-review-20261129/report.md): historical and
   September error comparisons by state. Seasonal is selected consistently, not
   switched per state after seeing test outcomes.
2. [Refresh receipt](../reports/john-final-review-20261129/refresh-receipt.json): real
   EIA workbook download, 10,251 checked rows, 153 October–December forecasts,
   retained previous snapshot and unchanged RECS profiles.
3. [Annual household audit](../reports/abel-household-review-20261129/report.md):
   held-out IDs, development-only factors, named baselines and larger apartment misses.

**Remaining evidence:** suitable observed monthly household data and real
prospective-user feedback. Monthly uncertainty must be tested with monthly data;
annual errors cannot be divided by twelve to create a monthly accuracy range.

## Complete final video — about 3 minutes 30 seconds

This is a recording guide, not a claim that the video has already been recorded.
Speak naturally and keep the app open before recording. Use the actual files and
results linked below; avoid displaying a pooled R² as household accuracy.

| Time | Screen | Suggested narration |
|---|---|---|
| 0:00–0:10 | HomePulse title and your name | “Hi, I’m Ghaida Aljuhani. HomePulse helps U.S. renters and home seekers compare electricity-planning scenarios before they have a home’s bill history.” |
| 0:10–0:30 | App with the two apartment profiles | “My example is a renter comparing two Massachusetts apartments. HomePulse combines monthly state electricity data with annual household survey patterns, then shows the calculation and the evidence behind each estimate. It is a planning tool, not a guaranteed future bill.” |
| 0:30–0:55 | [Architecture](architecture.md) | “Python and pandas prepare the data. SQLite stores checked snapshots. I compared XGBoost with a seasonal baseline and selected the baseline for users. HTML, CSS and JavaScript run the public interface, Plotly draws the map and charts, and the public API uses the same calculation.” |
| 0:55–1:35 | `src/homepulse/refresh.py`: `seasonal_rows`, then `refresh`; `peer_matching.py`: matching decision | “These are three engineering decisions. First, each state forecast uses the same month from the previous three years, with account information cut off three months before the target. Tests change later records and verify that earlier inputs stay unchanged. Second, matching expands from state to region to the nation only when survey support is insufficient. Third, a source update is validated before replacing the saved snapshot; a rejected update preserves working data.” |
| 1:35–2:40 | Live app: compare, support trail, annual evidence, calculation, download | “For December, I compare a one-thousand-square-foot apartment with an eighteen-hundred-square-foot apartment. The scenarios are about four hundred twenty-nine and five hundred nineteen kilowatt-hours. The difference is approximately ninety-one, calculated before rounding. The smaller apartment uses one hundred forty-nine Northeast survey homes; the larger expands to ninety-one nationally. Different comparison groups mean this is not guaranteed savings from size alone. Here I can inspect the annual error evidence, trace the calculation and download the assumptions with both results.” |
| 2:40–3:05 | [State errors](../reports/john-final-review-20261129/report.md), then [annual error table](../reports/abel-household-review-20261129/report.md) | “The seasonal method had lower historical state error, though its advantage in the new September check was small. For the five-plus-apartment category, annual average error was about two thousand five hundred thirteen kilowatt-hours, versus four thousand two hundred sixteen for the simple baseline. Overall household improvement was ten point six percent, below my original fifteen-percent goal.” |
| 3:05–3:30 | Return to app; brief limits/conclusion | “The comparison and public API work, and the workbook refresh keeps a checked fallback. In a separate real-bill test, the average miss was about two hundred sixty-six kilowatt-hours per bill. Monthly household reliability and uncertainty remain unestablished. Prospective-user testing is pending. The result is a transparent planning prototype that exposes its assumptions and support, with a clear path to further validation.” |

If real user testing is completed before recording, replace “testing is pending”
with a brief factual finding and the actual sample count; link the recorded results.
Do not substitute hypothetical feedback. If demonstrating the EIA data connection,
show the verified workbook route; authenticated API retrieval is not yet verified.

## Ready-to-send invitation for real user testing

“I'm testing a student electricity-planning app for people considering a home or
apartment. Could you try a few tasks for about 8–10 minutes? I want to know whether
the estimate and its limitations are understandable. I am testing the app, not you.
No address, electricity bill or personal account is needed. May I take anonymous
notes about where the instructions are clear or confusing?”

Use the [neutral task instructions](usability-test.md), then record only actual
observations in the [results sheet](usability-results.csv). Let participants explain
the number before teaching them its meaning. Do not report this invitation, a
rehearsal or automated checks as completed user research.
