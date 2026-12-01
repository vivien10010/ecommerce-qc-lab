# Production integration guide

## Stage 1: offline

Run against exported artifacts and historical QC records. Do not modify production. Compare predicted issue codes with human/customer findings.

Deliverables:

- benchmark table;
- missed issues;
- false positives;
- invalid evidence;
- repair suggestions requiring clarification.

## Stage 2: shadow mode

Run after article generation but before existing review. Report only to operators.

```text
Generated article -> structured extraction -> qc_check -> shadow report
                                             |
                                    existing human/customer QC
```

Compare:

- issues found only by the system;
- issues found only by humans;
- duplicate findings;
- time to review;
- revision count after delivery.

## Stage 3: assisted review

Attach the QC report to the reviewer workbench. A human approves blocker/high findings before revision. This exposes schema gaps while preserving accountability.

## Stage 4: selective automation

Automatically return only stable, high-precision checks such as:

- customer-confirmed price mismatch;
- explicit competitor domain;
- known 404;
- wrong-product image mapping;
- missing customer-required section;
- prohibited delivery/medical promise.

Keep nuanced judgments human-assisted:

- tone;
- incremental value;
- cultural fit;
- strategic angle;
- ambiguous source conflicts.

## Feedback loop

Every customer correction should become one of:

- a new confirmed fact;
- a source-precedence rule;
- a prohibited claim;
- an extraction example;
- a benchmark case.

Store the trigger, affected artifact, issue code, accepted fix, reviewer, and date. A rule without evidence cannot enter the production checker.
