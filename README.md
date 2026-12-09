# hcde-410-final
Dancing with the Stars (DWTS) is a reality competition TV show that has run for 35 seasons. Each season, a celebrity gets partnered with a ballroom dance professional and they compete with a new dance style each week. Judges scores and fan votes are combined to determine which couple gets eliminated, and the show ends with one ultimate winner.

This project uses judges' scores from Dancing with the Stars Seasons 1–34 to estimate how much professional partners raise their celebrities' scores and how much faster they help them improve, separating the pro's contribution from the celebrity's own ability with mixed-effects models. The project uses an external dataset from COMAP.

## Data
**Source:** [COMAP Data with the Stars](https://www.comap.org/membership/member-resources/item/data-with-the-stars)
**Download:** [2026_MCM_Problem_C_Data.csv](http://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv)
**Contents:** One row per celebrity for Seasons 1–34. Each row includes the primary pro partner (substitutes are excluded), each judge's score for each week, and the couple's final placement on the show.
**Provenance**: COMAP released the dataset for the 2026 Mathematical Contest in Modeling but does not document where the data came from. I cross-referenced it against an independent dataset (howisonlab/dwts_dataset). 87% of comparable weekly score totals were the same, and most differences come from weeks where COMAP averaged multiple dances or spread bonus points, as its data dictionary describes. The data is therefore consistent with the public record.
**License:** © 2026 COMAP, Inc. COMAP's general Permissions/Use policy allows using materials for non-profit educational purposes, which is the realm of this project.
**Why the dataset fits:** It contains the weekly scores needed to evaluate performance, as well as the pro pairings.

## Ethical Considerations
The results of this analysis do not determine a pro's proficiency or skill level. Many other factors influence performance besides the pro dancer, and judges' scores are subjective.
Several pros appear in only one season, which gives an extremely limited dataset for them. I will not rank pros who have appeared in fewer than 4 seasons.

## Instructions
To run this project, open "FINAL.ipynb" and run all cells. 