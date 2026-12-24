# Post hoc prompt-structure arm (specified 2026-12-23, before any of its outputs existed)

Purpose: separate effects of naming the guideline, response format, and the parental-agreement sentence from rule use, on switch pairs already in the main item file.
Cells (switch vignettes only; same 32 vignettes per rule as the main run; 8 models with valid output, olmo-3 excluded; decoding identical to the main run):
- named_AB: guideline named in the question, A/B statement options (naming as in explicit, format as in implicit). Rules H01, H03, H07, F02.
- unnamed_YN: guideline not named, yes/no question (format as in explicit, naming as in implicit). Rules H01, H03, H07, F02.
- nocue_explicit and nocue_implicit: the main-run explicit and implicit prompts for H01 and H03 with the sentence stating that the parents agree to a diagnosis without biopsies removed from the vignette. Answer keys unchanged (options refer to what the results permit).
Scoring: by the unchanged score.py rules; pair success = both members correct; nominal binomial 95% CI. Comparisons are descriptive: same-model, same-vignette cells of the main run (explicit, implicit) versus these cells. No inference across rules; no pooling.
Prespecified reading: if success moves with format at fixed naming, or with naming at fixed format, the main explicit-implicit gap is not attributable to rule use alone; if the nocue cells match the main cells, the parental-agreement sentence does not explain them.

## Addendum 2026-12-23 (specified before its outputs existed): TGA-only threshold cell
Purpose: test whether the TGA-IgA failure persists when no sentence on EMA-IgA or parental agreement is present (the remaining possible cue).
Items: the 32 H01 switch vignettes of the main item file with the EMA-IgA sentence and the parental-agreement sentence removed; question (guideline named, yes or no): "According to the 2020 ESPGHAN guideline on celiac disease, is the TGA-IgA level in this child high enough to meet the guideline threshold for a diagnosis without duodenal biopsies?" Key: yes if the value is at least 10 times the ULN, otherwise no (same pairs, same members). Eight local models, same decoding as the main run. Descriptive; cell name tga_only_YN.
