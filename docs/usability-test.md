# HomePulse: short prospective-user test

**Status: prepared November 29, 2026. No participants or results yet.**
Run this with 3–5 people who rent, plan to move, or compare homes. Allow 8–10 minutes
per person. Use participant IDs P01–P05, not names. Do not collect addresses, bills,
account numbers or recordings unless the participant explicitly agrees.

## Opening script

“I’m testing HomePulse, not testing you. It is a prototype for comparing electricity
planning estimates. Please say what you think as you use it. You can stop at any time.
I’d like to write down what is clear or confusing; is that okay?”

Open [HomePulse](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/).
Do not explain the calculation before the tasks. Observe first; record any help given.

## Tasks and neutral questions

1. **Find an apartment estimate.** Choose Massachusetts, December 2026, an apartment
   in a building with 5+ apartments, and 1,000 sq ft. Ask: “What does the result mean?
   What period and unit does it use? Is it a measurement, a bill, or an estimate?”
2. **Find its evidence.** Ask: “Where does this estimate come from? Why did it use
   Northeast homes instead of only Massachusetts homes? Does 149 mean it is accurate
   for your apartment?” Let the person find the matching evidence themselves.
3. **Compare two homes.** Open Compare two homes. Keep Home A at 1,000 sq ft and
   set Home B to 1,800 sq ft, with the same state, month and type. Ask which profile
   is estimated to use more and what else they would want to know before choosing.
   Ask them to download the comparison report.
4. **Check the limits.** Open Annual accuracy evidence. Ask: “What period was tested?
   Does the annual error tell you how far next month’s estimate might miss?
   What would you use HomePulse for, and what would you check elsewhere?”
5. **Try an input change.** Change only Home A’s state or size. Ask whether Home B
   should change. Observe whether they notice the updated comparison and support group.

## Answers for the observer (do not lead the participant)

- Result is a monthly kWh planning scenario; it is not an actual bill or measured use.
- State residential forecasts and a survey-weighted annual household factor are combined.
- The Massachusetts comparison has 17 matching records, below the support threshold;
  149 Northeast records support the selected profile. Count is evidence volume, not accuracy.
- In the November 29 snapshot for December, A is approximately 429 kWh and B 519 kWh. A uses Northeast records, while B expands to U.S. records. Values
  may change with later snapshots. The difference is not guaranteed savings.
- Error evidence is annual and national by home type. It does not establish monthly
  error, apartment-specific accuracy or uncertainty in the difference between two homes.
- Changing A should leave B’s profile unchanged; changing the shared month updates both.

## Record observations

Use [the blank results sheet](usability-results.csv). Record unprompted answers,
completion with/without help, misunderstandings, and exact quotes only when actually
said. Do not fill results from your expectations. Report the actual denominator.

Before testing, set these targets: at least 4 of 5 participants (or 3 of 3 / 4 of 4)
can obtain and compare estimates without help, identify monthly kWh, and distinguish
a planning estimate from a bill. Every participant should recognize that the annual
check does not validate monthly household accuracy. These are formative design targets,
not a statistical claim of usability or model validity.

## Debrief and follow-up

Ask: “What was confusing? What would make this useful for your decision?”
Summarize the top 2–3 observed problems, change the interface accordingly, and retest
those tasks. Record the version/date. If someone is confused, report it rather than
changing their answer. Include a short real-results summary in the final presentation;
if testing is not completed, label it pending.
