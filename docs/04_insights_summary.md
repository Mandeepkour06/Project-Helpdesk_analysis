# 4. Insights summary

**Headline:** across 5,079 timed tickets, the average resolution is **30.1 hours** (the median is only **15.1**, so a minority of slow tickets drag the average up) and **31.5%** of tickets miss their SLA. Nearly one in three. Where those misses come from is the interesting part.

## 1. Hardware is the single biggest problem
Hardware tickets breach **55.4%** of the time and average **51 hours**. They are only 15% of volume but cause **27%** of all breaches. Network is next at 43.6%. In contrast, password and access requests (the largest category) breach only 10.6%.

![category](../images/breach_by_category.png)

*Likely cause (hypothesis, to be checked with the team):* hardware fixes need parts or a site visit, which a calendar-hours SLA doesn't allow for. Worth asking whether hardware needs its own SLA or a spare-parts stock.

## 2. The most urgent tickets are missed most often
Breach rate by priority: Critical **37.3%**, High 35.1%, Medium 30.6%, Low 29.3%. It should go the other way round. Critical tickets are concentrated in Network and Security, which are slow categories, so urgency is not translating into speed.

## 3. Weekend tickets are in trouble
Only 7% of tickets arrive at weekends, but they take **53 hours** on average (weekdays: 28) and breach **48.7%** of the time (weekdays: 30.2%).

![weekend](../images/weekend_vs_weekday.png)

## 4. One agent stands out
Tara's breach rate is **51.3%** against a team range of roughly 20-35%. She accounts for 13% of all breaches from 8% of the volume. This is better read as a workload/skills question than a performance one, since the data can't say which tickets she was handed. Without her, the team's breach rate would be 29.8%.

![agent](../images/breach_by_agent.png)

## 5. Reopens and happiness
6.7% of tickets are reopened, evenly across categories (5.8-7.5%), so it looks like a general quality habit, not one weak area. Satisfaction dips when things go wrong: CSAT is 3.93 for tickets that met SLA vs 3.83 for breached, and 3.90 vs 3.79 for reopened. Small gaps, but consistent in direction.

## 6. The backlog needs attention today
48 tickets are open on 1 Jan 2026 and **27 are already past their SLA**, including **1 Critical** and **10 of the 12 High-priority** tickets.

## Recommendations
1. Review the hardware workflow (parts, site visits) or give it its own SLA.
2. Escalation rule for Critical tickets that reach 75% of their window.
3. Agree weekend cover (on-call rota) or publish a weekend SLA.
4. Look at ticket assignment for the slowest agent before drawing any conclusion about people.
5. Fix the source system: stop blank close times and close-before-create entries at entry.

## Honest limits
- The data is **synthetic** (see README), so the specific numbers illustrate the method; they are not findings about a real company.
- CSAT exists for only about 55% of tickets.
- Calendar-hours SLA overstates breaches for tickets raised late on Friday.
