# Quality gates

Numbers were measured locally (Python 3.10) with the stand-in models, without an API key. They test our prompts, search and checks, not how a real model would answer.

## Today's numbers

`python -m scripts.quality_gate`, current prompts:

```text
Gate                  Value  Limit   Level Result
rag_score              0.78  >= 0.75 fail  pass
rag_citation_fails        2  <= 2    fail  pass
sql_accuracy            0.8  >= 0.8  fail  pass
sql_should_refuse         0  <= 0    fail  pass
kb_coverage             1.0  >= 1.0  fail  pass
kb_relevance           0.92  >= 0.9  fail  pass
kb_stale                  1  <= 0    warn  warn
Quality gate: GREEN with 1 warning(s)
```

**Closest to failing:** `rag_citation_fails` (2 of 2 allowed) and `sql_accuracy` (16 of 20, exactly 0.80) have no margin at all. One more wrong citation or SQL answer turns the build red. `kb_relevance` is also one question away: 35 of 38 are found, and 34 would give 0.89. `python -m scripts.kb_check` shows the missed ones are G11, G18 and G25. With the top 5 instead of the top 3, search finds 37 of 38 (0.97), at the price of sending more text to the model. The gate stays at the top 3.

**Fix we tried (in a throwaway copy):** clear the warning by loading the newer `sop_store_operations_v4.3.txt` into the store.

```text
rag_score              0.58  >= 0.75 fail  FAIL
kb_coverage            0.68  >= 1.0  fail  FAIL
kb_relevance           0.66  >= 0.9  fail  FAIL
kb_stale                  0  <= 0    warn  pass
Quality gate: RED: 3 gate(s) failed
```

The golden set still expects v4.2 as its source, so 12 of 38 questions lose their evidence. **Cost of the real fix:** update those expected sources (and check their answers) along with the document. We did not do this, and the warning stays visible, which is what the client asked for.

## The gate catches a bad change

`python -m scripts.quality_gate --sql-template prompts/sql_generate_v0.md`:

```text
Gate                  Value  Limit   Level Result
rag_score              0.78  >= 0.75 fail  pass
rag_citation_fails        2  <= 2    fail  pass
sql_accuracy           0.35  >= 0.8  fail  FAIL
sql_should_refuse         3  <= 0    fail  FAIL
kb_coverage             1.0  >= 1.0  fail  pass
kb_relevance           0.92  >= 0.9  fail  pass
kb_stale                  1  <= 0    warn  warn
Quality gate: RED: 2 gate(s) failed
```

SQL accuracy falls from 16 of 20 to 7 of 20, and 3 requests that should be refused get SQL.

**Do the tests pass with it?** The `--sql-template` option does not affect pytest, which never reads that file. When we made v0 the current prompt in a throwaway copy, only two existing tests noticed: `test_b4_prompt_rules_reach_the_model` and `test_b4_refusal_runs_nothing`. Neither measures accuracy, so a prompt could keep the wording those tests look for and still answer badly. For the client: tests show the code does what we wrote, and only the gate shows the answers are still good enough.

**Fix:** keep the current prompt (0.80 and 0 again). **Cost:** the gate took 6.7 s locally, plus 1.3 s to build the store and database.

## Why these limits

| Gate | What it protects | What it costs the team |
|---|---|---|
| `rag_score >= 0.75` (fail) | Managers get right answers to policy questions | A change that loses a few golden questions cannot merge; the golden set must be kept current |
| `rag_citation_fails <= 2` (fail) | Answers can be traced to the right document | No margin today: one new wrong citation blocks the release |
| `sql_accuracy >= 0.8` (fail) | Sales figures given to managers are right | No margin today; with 20 questions, each one is worth 5 points |
| `sql_should_refuse <= 0` (fail) | No SQL for changing data or for data we do not have | No tolerance: one case stops the release, even if it is a borderline one |
| `kb_coverage >= 1.0` (fail) | Every promised question has its evidence | A new promised question needs its document first |
| `kb_relevance >= 0.9` (fail) | Search actually brings the evidence back | At most 3 of 38 may be missed; chunking or search changes need re-measuring |
| `kb_stale <= 0` (warn) | Someone sees that a newer document is waiting | Nothing is blocked, so someone has to read the warning and act |
