# Method notes

Working notes on design decisions. Write down what you tried, what you chose,
and why, including approaches that did not work. These notes become the
methods section of the write-up.

## 1. Synthetic patients and staff
- Synthea version (git commit), seed, population size, and generation date:
- Staff roster: number of users, departments, roles, and how they were chosen:
- Care relationships: `assign_care_teams` or Synthea encounters, and why:
- Share of VIP and employee patients (`mark_special_patients`):

## 2. Access-log simulator
- Accesses per user per day, and the source or reasoning for that figure:
- Share of normal accesses outside working hours (night shifts, emergency):
- Action mix (view / edit / print) for normal accesses:
- For each injected scenario: number of incidents, accesses per incident,
  timing rules, and how targets are chosen:
- Seeds used for the training and test periods:

## 3. Features and isolation forest
- Features used (`features.FEATURE_COLUMNS`) and any added or dropped:
- Training period (normal accesses only) and test period:
- Isolation forest settings (`n_estimators`, `max_samples`):

## 4. Graph methods
- Reference period used to build the user–patient graph:
- Peer-access score definition and any weighting tried:
- Other graph measures compared (out-of-team rate, random-walk proximity):

## 5. Alert budget and review
- Alert budget(s) used (alerts per 1,000 accesses) and justification:
- How flagged accesses are grouped into alerts (user per day, or other):
- Review-time exercise: who reviewed, how many alerts, what information they saw:

## 6. What did not work
-
