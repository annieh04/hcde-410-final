# hcde-410-final
This project uses judges' scores from Dancing with the Stars Seasons 1–34 to estimate how much professional partners raise their celebrities' scores and how much faster they help them improve, separating the pro's contribution from the celebrity's own ability with mixed-effects models. It uses an external dataset from COMAP.

## Data
**Source** https://www.comap.org/membership/member-resources/item/data-with-the-stars  
**Link:** http://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv

**Contents:** One row per celebrity for Seasons 1–34, including the primary pro partner (excludes substitues), each judge's score for each week, and the couple's final placement on the show.  

**Provenance:** COMAP released the dataset for the 2026 Mathematical Contest in Modeling but does not document where the data came from. I cross-referenced it against an independent dataset(howisonlab/dwts_dataset): 87% of comparable weekly score totals were the same, and most differences come from weeks where COMAP averaged multiple dances or spread bonus points, as its data dictionary describes. The data is therefore consistent with the public record.  

**License:** © 2026 COMAP, Inc. COMAP's general Permissions/Use policy allows using materials for non-profit educational purposes, which is the realm of this project. 

**Why the dataset fits:** It contains the weekly scores needed to evaluate performance, as well as the pro pairings.     

**Ethical considerations:**
- The results of this analysis don't determine the pros proficiency or skill level. There are countless other factors that influence performance aside from the pro dancer, including the fact that judges' scores are subjective.
- Several pros only appear in one season. This provides an extremely limited dataset for these pros. I will not rank pros who have less than 4 seasons.

## Instructions
To run this project, open "FINAL.ipynb" and run all cells. 