# The eight questions, with examples

1. [Count or rate](#1-count-or-rate)
2. [How many cases](#2-how-many-cases)
3. [Size and wording of a change](#3-size-and-wording-of-a-change)
4. [Against a simple rule](#4-against-a-simple-rule)
5. [Data it had already seen](#5-data-it-had-already-seen)
6. [Change in the mix](#6-change-in-the-mix)
7. [Measured the same way](#7-measured-the-same-way)
8. [What the source says](#8-what-the-source-says)

Examples marked with a link come from projects in [my other repositories](https://github.com/Manali-Aranke), where the data and the working are published.

## 1. Count or rate

A count mostly tells you which group is biggest. Divide by the size of the group before ranking.

- [HR attrition](https://github.com/Manali-Aranke/hr-attrition-dashboard): R&D had the most leavers, 133 of 237. Its rate was 13.8%, the lowest of the three departments. Sales lost 20.6%.
- [Food waste](https://github.com/Manali-Aranke/food-waste-india): India is 2nd of 189 countries by total tonnes and 181st per person.

A count is still right for some decisions, such as how many exit interviews to schedule or where most of the volume sits. Say which decision each one serves.

**If the group sizes are missing**, ask for them. Without them the claim is "Can't tell".

## 2. How many cases

Work out the range for any share based on fewer than a few hundred cases.

- [Retention report](https://github.com/Manali-Aranke/retention-case-study): "18.8% of reviews are positive" was 3 of 16. The range is 6.6% to 43.0%, so it can't support a statement about how staff feel.

Below about 30 cases, report the count ("3 of 16 reviews") in place of the percentage. The range covers chance only. It says nothing about who was left out of the sample.

## 3. Size and wording of a change

40% to 48% is a rise of 8 percentage points, or 20% relative to where it started. "An 8% increase" is neither. Give both values and let the reader see them.

Then ask if the gap could be chance. `compare` gives its range. If the range includes zero, more cases are needed before anyone acts on it. For a fall from 4 complaints to 2, report the counts.

A before and after comparison can't show the cause. Other things changed in the same weeks. A control group, or at least a group that didn't get the change, is what makes the cause believable.

## 4. Against a simple rule

A score means little until you know what no effort would score.

- [IPL team rating](https://github.com/Manali-Aranke/ipl-team-rating): the higher rated team won 52.2% of 1,227 matches. Picking the side that bats second won 54.5%.

When the thing being predicted is rare, accuracy hides failure. If 4% of customers leave, saying "nobody leaves" is 96% accurate and finds none of them. Ask how many leavers the model caught, and how many of the customers it flagged really left.

## 5. Data it had already seen

- [House prices](https://github.com/Manali-Aranke/house-price-prediction): a model reported as 99% accurate scored 0.876 on houses it had not seen. The 99% was its score on the houses it had learned from.

Ask: "Which records was this measured on, and were any of them used to build it?" The same question applies to a rule, a segment or a threshold that was chosen by looking at the data and then scored on that data.

## 6. Change in the mix

A total can move because the groups inside it changed size. If more of the work now comes from the harder group, the total falls even when every group improves.

`mix` shows each group, its share of the volume, and what the total would have been with the first period's mix. When the groups and the total disagree, report the groups.

The mix shift is itself a finding. Someone may need to plan for more of the harder work.

## 7. Measured the same way

Compare the definitions as well as the numbers:

- **Period.** A full month against a part month, or a peak season against a quiet one.
- **Definition.** "Active" meant a login last year and a purchase this year.
- **Who is counted.** One figure includes trial users and the other doesn't.
- **Kind of score.** One model's test result against another model's training result.

If the definitions aren't written down, the verdict is "Can't tell" until they are.

## 8. What the source says

Open the source and find the sentence or the table.

- [Retention report](https://github.com/Manali-Aranke/retention-case-study): of six facts stated in the report, one held up. In one of the others, two scores dated 2023 came from about 2006 and covered the UK only.

Check the year, the place, who was asked, and whether the figure is measured or estimated. If the source can't be opened, the claim is "Can't tell", and it stays out of the slide until someone finds it.
