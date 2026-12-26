# What Makes Open-Source Contributors Come Back? Research Protocol

Ishwari Deshmukh · Protocol v1.0 · 23 December 2026

## Feasibility verdict

Feasible, provided the scope stays observational and focused. Public GitHub data covers PRs, reviews, comments, labels and merge events. It does not cover motivation, skill, free time, or conversations on Discord and mailing lists. The study can therefore report **associations**, not causes.

| Question | Feasibility | Main threat |
| --- | --- | --- |
| RQ1 Response time | High | PR quality affects both response speed and return |
| RQ2 Accept or reject | High | Some projects land code while the PR shows as closed, not merged |
| RQ3 Beginner labels | Medium | Contributors choose these issues themselves; many PRs link no issue |
| RQ4 Feedback quality and sentiment | Low to medium | Sentiment tools are unreliable on technical text |
| RQ5 Time to merge | Medium | Only exists for merged PRs |
| RQ6 Repository traits | Medium | The effective sample is the number of repositories, not PRs |
| RQ7 Strongest predictors | Medium | Predictive importance is not causal importance |

**Prior work.** The response-time question has been studied. [Hasan et al. (MSR 2023)](https://arxiv.org/abs/2304.08426) found that newcomers answered by a human within a day were more likely to contribute again in nine of ten projects. Position this project as a replication and extension on a newer cohort with a stricter time design, not as a first discovery.

## Definitions

- **Unit of analysis:** one contributor in one repository.
- **Index PR:** the person’s earliest PR in that repository, checked against the repository’s full PR history.
- **Newcomer:** a human index-PR author with no earlier commits in the repository and no evident maintainer role at that time.
- **Landmark:** day 7 after the index PR opens. All exposures are measured using only events up to this point.
- **Contribution episode:** the index PR plus any resubmissions of the same work.
- **Retained (primary):** opens a PR outside that first episode, after the landmark and within 180 days of it.
- **Sensitivity checks:** 3 and 14 day landmarks; 90 and 365 day horizons; return as any PR, issue or comment; return with a merged PR.

**Why a landmark?** A contributor who is still around has more chances to receive replies and merges. Measuring exposures and outcomes over overlapping time lets the outcome leak into the cause. The cost: people who open a genuinely new PR before day 7 leave the primary analysis. Report how many, and analyse them separately.

### Resubmissions

A later PR is eligible if it has the same author and repository, the earlier PR was not merged, and it opened before that PR closed or within X days afterwards. It counts as a resubmission if any rule holds, checked in order:

1. The author or a maintainer says it replaces or continues the earlier PR. No time limit applies.
2. Both link the same issue, even if the code differs. For broad tracking issues, changed lines must also overlap.
3. With no shared linked issue, changed lines overlap substantially, ignoring changelogs, lockfiles and generated files.

Otherwise it is a new contribution. A resubmission never counts as a return.

- **Choosing X:** use the gaps between closure and resubmission in hand-confirmed pilot pairs, searched without a time limit. Never use retention results. Proposed rule: the smallest window covering 90% of confirmed pairs.
- **One window:** apply the same X to all repositories and report how they differ.
- **Sensitivity:** repeat with 7, 14 and 30 days, plus values either side of X.
- **Validation:** hand-label a random sample of accepted and rejected pairs, blind to retention. Report precision and recall. Set the meaning of “substantially” from the pilot.
- **Recording:** H2’s primary analysis uses the episode outcome at day 7, with the index PR outcome analysed separately. Store both and a resubmission flag. The episode outcome partly reflects persistence, so report the two side by side.

## Cohort and observation period

- **Index PRs:** 1 January 2024 to 30 June 2025.
- **Follow-up:** every primary observation window closes by early January 2026.
- **Why this window:** GitHub added settings to [restrict who can open PRs](https://github.blog/changelog/2026-02-04-new-repository-settings-for-configuring-pull-request-access/) in February 2026. Ending primary follow-up earlier avoids that policy change.
- **Remaining concern:** AI-assisted PRs grew during the window. Control for calendar quarter and flag identifiable agent-authored PRs.
- **365 day sensitivity:** it runs into the 2026 changes, so label it as such.

With a fixed horizon that everyone completes, the yes/no outcome has no right-censoring. Time-to-return analysis still does: people with no second PR by the cutoff are censored, not “never returning”.

## Hypotheses

| ID | Hypothesis | Comparison | Status |
| --- | --- | --- | --- |
| H1 | A faster first human maintainer response goes with higher retention | Under 24 h, 1 to 7 days, none by day 7 | Confirmatory |
| H2 | First PR outcome is associated with retention | Episode outcome at day 7: merged, closed unmerged, still open | Confirmatory |
| H3 | Beginner-labelled issues go with higher retention | Linked issue labelled before the PR opened, versus linked issue without the label | Confirmatory |
| H4 | Explanatory, actionable feedback goes with higher retention | Hand-coded rubric on a sample | Exploratory |
| H5 | Among PRs merged by day 7, faster merge goes with higher retention | Hours to merge | Exploratory |
| H6 | Repository activity and size are associated with retention | Activity in the 90 days before the index PR | Exploratory |

RQ7 is answered by model comparison, not a hypothesis test.

**Feedback quality.** Do not treat sentiment as quality: “This breaks the API because…” may score negative and still be excellent feedback. Code a sample on three yes/no items (gives a reason, gives a next step, acknowledges the effort), use two raters, and report Cohen’s kappa.

## Confounders

Control for these, all measured as of the index date:

- PR size (lines and files changed), draft status, tests included, linked issue.
- Contributor account age and earlier public activity.
- Repository, calendar quarter, newcomer volume and maintainer activity.
- Event-driven contributions such as Hacktoberfest or GSoC, where detectable.

Today’s star or follower counts must not be used to describe a 2024 event. That is temporal leakage.

## Repository selection

1. Define the frame: public, not a fork, a software project (no tutorials or link lists), created before 2022, accepting outside PRs, and using GitHub merges for most accepted work.
2. Require enough newcomers during the cohort window (start with 50 or more).
3. Stratify by newcomer volume and primary language (Python, JavaScript/TypeScript).
4. Sample **randomly** within each stratum. Do not hand-pick famous projects.
5. Record every excluded repository and why.

Pilot with 3 repositories, then scale to 30 to 40.

**Power, as a planning assumption.** With a 20% baseline return rate, detecting a 5 point difference (80% power, 5% two-sided significance) needs about 1,100 newcomers per group if observations are independent. Contributors cluster within repositories, so the real requirement is higher. Re-estimate from the pilot.

## Data collection strategy

**Authentication.** A read-only fine-grained personal access token, kept in an environment variable and never committed.

**Three passes:**

1. **Sampling frame:** find candidate repositories with the Search API and save the full candidate list. Search returns at most 1,000 results per query, so split queries by date or star range.
2. **Full PR history:** for each repository, fetch light fields for every PR (author ID, created, closed, merged, merged by). This is what identifies true first PRs.
3. **Cohort detail:** for index PRs only, fetch reviews, comments, review threads, timeline events and linked issues with their label history.

**Limits.** An authenticated user gets 5,000 REST requests per hour and a separate 5,000 GraphQL points per hour. [Secondary limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) also apply. GraphQL connections take at most 100 items per page.

**Engineering rules:**

- Follow cursors until there is no next page, including nested connections.
- Read the rate limit headers, wait for reset or retry-after, and back off on failures.
- Save raw responses unchanged, then transform. Save cursors so a run can resume.
- Keep “no event happened” distinct from “we failed to fetch it”.

**Bots.** Combine account type, the \[bot\] suffix and a manual review of very high-volume accounts. Keep bot responses as their own variable; do not count them as human response.

**First-PR traps.** Join on account ID, not username. Check earlier commits. Verify what authorAssociation means before relying on it, because it may describe the relationship now rather than at PR time. Deleted accounts cannot be followed; count and exclude them.

**Ethics.** Pseudonymise contributors, publish aggregates, and do not republish comment text. Read GitHub’s Acceptable Use Policies on research use before collecting.

## Analysis plan

- **Descriptive:** return rates with confidence intervals, per repository as well as pooled, to catch Simpson’s paradox.
- **Effect sizes:** risk differences first, odds ratios second.
- **Models:** logistic regression with repository-clustered errors or a mixed-effects model (statsmodels). Time-to-return with Kaplan-Meier and Cox models (lifelines).
- **Multiple testing:** Holm correction across the confirmatory tests.
- **Prediction (optional):** only day 7 information. Split by time and by held-out repository. Compare logistic regression with a shallow tree, using a boosted model as a benchmark. Report PR-AUC, Brier score and calibration.
- **Pre-commitment:** commit this protocol to Git before looking at any exposure against retention. The pilot may set X, the overlap threshold and the number of repositories; log each change with its reason.

## Roadmap

Rough plan for 8 to 10 hours a week, about 14 weeks.

| Milestone | Weeks | You produce | Gate to pass |
| --- | --- | --- | --- |
| M0 Protocol | 1 | Edge-case rules, final hypotheses | You can defend each definition |
| M1 API pilot | 2 to 3 | Your own paginated, rate-aware collector on 1 repository | 20 records match the GitHub web page |
| M2 Schema | 4 | ER diagram and PostgreSQL DDL | Keys and grain explained |
| M3 Full collection | 5 to 6 | Raw data and collection log | Exclusions counted |
| M4 Cleaning | 7 | Cohort table and data quality tests | One row per contributor and repository |
| M5 EDA | 8 | Distributions and anomalies | No chart without a denominator |
| M6 Statistics | 9 to 10 | Tests, models, sensitivity checks | Claims match the evidence |
| M7 Prediction (optional) | 11 | Model comparison | Leakage audit passes |
| M8 Dashboard | 12 to 13 | Streamlit app | A maintainer can act on it |
| M9 README | 14 | Methods, findings, limits, reproduction steps | A stranger can rerun it |

Each milestone runs the same way: concept, your attempt, code review, revision.

**Scope guard.** If time is short, drop M7 first, then H4.

## Protocol changes

**26 December 2026 (v1.1), before any retention results were examined**

- Repository eligibility, including the minimum of 50 first-time PR authors, is judged on 2023 data only. This replaces the cohort-period threshold above.
- Candidates come from GH Archive instead of the GitHub Search API.
- Qualifying repositories stay in the sample whatever happens to them later.

Reason: a repository that declined during the study period should not drop out.