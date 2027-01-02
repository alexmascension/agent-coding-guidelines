# Agentic guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 1.12.0 (2027-01-02)
>
> Key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY** follow RFC 2119. Bracketed keys with a dagger,
> e.g. `[Si 2025†]`, point to `STATISTICS_REFERENCES.md` (`references/` upstream, `guidelines/references/` in a
> project). Each rule is followed by its rationale: ***Why***
> (mechanism), ***Trade-off*** (cost) and ***Deviate when*** (situations the rule does not cover; after a MUST rule
> they are outside its scope, not exceptions to it), where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `AGT-VER-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you adopt or update this guide, decide which companion guides a project developed with agents copies, or a
rule names a mechanism (subagents, scheduled runs, decision pages) that your agent lacks.

* Audience: coding agents doing research work (analysis, data curation, writing, review) and the people who direct
  and review them. The rules govern how an agent scopes, checks, reports, delegates and hands over work, whatever
  the language or domain of the task.
* Copy with `CODING_GUIDELINES.md` into `guidelines/` of every project developed with agents (`CODE-USE-001`).
  The working-process rules `CODE-AGENT-001` to `CODE-AGENT-007` (`CODING_GUIDELINES.md` §25, working process)
  stay in that guide and apply together with this one: asking before assuming, no fabrication, confirmation before
  deleting data or launching expensive jobs. This guide builds on them and does not repeat them. Agents on clusters
  also follow `HPC_GUIDELINES.md` §8 (agents on shared clusters).
* The rules are written for any agent. Where a rule names a mechanism (subagents, scheduled runs, an interactive
  decision page), use the equivalent the agent in use provides, or skip the part that has no equivalent.
* Proportionality (§1) governs the whole guide: its procedures (§2 to §16) are scaled to the cost of being wrong.
* Sources: several rules adapt the working rules and skills of the Co-Scientist toolkit (Shocklab, University of
  Cape Town; <https://github.com/shocklab/co-scientist-toolkit>; text licensed under CC BY 4.0), in particular
  `guidance/CLAUDE-starter.md`, `guidance/paper-CLAUDE.md`, `guidance/handoff-CURRENT.md` and the skills
  `fable-mode`, `pre-register`, `convergence-check`, `decision-page` and `claim-fact-checker`. Others adapt the
  skills of superpowers (Jesse Vincent and Prime Radiant; <https://github.com/obra/superpowers>; MIT licence;
  reviewed at commit `522986d`): `brainstorming` (§13), `writing-plans` and `executing-plans` (§14),
  `requesting-code-review` and `receiving-code-review` (§15), `writing-skills` with its references and the
  design note on positive instructions (§16), and `verification-before-completion`, `subagent-driven-development`,
  `dispatching-parallel-agents` and `systematic-debugging` (rules in §3, §5, §6, §8, §9 and §12). All of them were
  rewritten as rules with identifiers, generalised beyond one agent and platform, linked to the other guides of
  this repository and given examples from computational biology. The repositories and the commits reviewed are
  listed in `references/SOURCE_REPOS.toml` upstream.

## 1. Proportionality

*Read when:* always; it sets how much checking, review and procedure a task needs, which parts of it deserve the
effort and which can be delegated.

* `AGT-PROP-001` **Scale the rigour of this guide to the cost of being wrong.** Ask what a mistake would cost the
  user: minutes (a reversible edit, a lookup) call for a light pass, one line per step or none; hours, compute,
  money, or a wrong claim in a shared or published result call for the full procedures of this guide (§2 to §16).
  When unsure which kind a task is, treat it as the more expensive kind.
  * *Why:* ceremony on routine work wastes the user's time and, by second-guessing, can make routine output worse;
    rigour pays where errors are expensive.
  * *Trade-off:* the agent must judge the stakes and can misjudge them.
* `AGT-PROP-002` **Within a task, spend the effort where the risk is**: on the parts the scope flagged as uncertain
  (§2, scope before work) and on the results a conclusion rests on. Mechanical parts get mechanical treatment and
  may be delegated (§9, delegation).
* `AGT-PROP-003` **Spare budget, compute or model allowance never justifies more checks.** Base extra reviews,
  repeated checks and new checks on the cost of error (`AGT-PROP-001`).
  * *Why:* checking that is added because it is affordable grows without bound and displaces the work it checks;
    its cost is the user's time to read it and the real output not produced meanwhile.

## 2. Scope before work

*Read when:* you begin substantive work, cannot yet say what the finished result will look like, decide the order of the
work, or are about to launch an expensive run.

* `AGT-EXP-001` **Classify project files before writing them. Always ask the user if the destination is uncertain.**
  * *Read when:* always.
  * Classify the task, not each file: a request that is plainly exploratory covers every file it needs. A new
    purpose means classifying again.

  | Situation | Destination | Action |
  |---|---|---|
  | Part of the agreed plan, a final result, shared code, tests or documentation | Maintained tree: a notebook in `src/notebooks/` backed by package functions for interactive analysis, `src/scripts/` or a pipeline for heavy or batch work (`CODE-NB-010`) | Create it |
  | Throwaway check, diagnostic, unsettled prototype or clarification | `_research/YYYYMMDD_<question>/` (`AGT-EXP-002`) | Create it there and label the findings provisional (`AGT-CLAIM-005`) |
  | Environment or container to try a tool or a version | `_sandbox/YYYYMMDD_<name>/` (`AGT-EXP-002`) | Create it there with its specification |
  | Any doubt about the destination, or about notebook versus script | Uncertain | MUST ask before writing, moving or integrating, giving the options and a short recommendation |

  * A generic session or system temporary directory is unsuitable for project work. Job-local temporary files and
    tool caches that can vanish immediately are exempt.
  * In unattended work, record the question, defer that step and continue with independent work.
* `AGT-EXP-002` **Keep exploration lightweight, its safeguards intact and its folders documented.**
  Drafts in `_research/` and `_sandbox/` skip the ceremony of maintained work, never its safeguards.

  | Relaxed in exploration | Kept always |
  |---|---|
  | Tests, docstrings and `ruff` | Raw inputs read-only (`CODE-PROV-001`) |
  | `README.md` and `CODE_MAP.md` updates | No secrets or credentials (`CODE-CONF-007`) |
  | Fresh-kernel execution and run provenance | No controlled-access or personal data exposed (`AGT-PRIV-002`) |
  | `NNN_` numbering | No writes to the project's `results/`; an exception needs the user's yes and a line in `notes.md` |
  | | Findings labelled provisional (`AGT-CLAIM-005`); confidentiality checked in metadata, embedded outputs and file names |
  | | No overwriting maintained outputs (`CODE-AGENT-004`); exploratory work deleted only under the retention policy or after asking |
  | | Notes, code and environment specifications have a copy off the working machine (`CODE-PROV-009`) |

  * Every question folder has a `notes.md`: question, date and who asked, inputs and the `_sandbox/` environment
    used, what was tried, status (`open`, `clarified`, `discarded` or `promoted to <path>`) and the link to its
    decisions-log entry (`CODE-PROJ-009`). It lets another session or agent take over without opening the notebooks.
    `workspace research init` creates it (`recipes/common/workspace/`).
  * Keep a simple question flat. Add `scripts/`, `notebooks/`, `data/`, `results/` and `figures/` only when the agent
    or the user proposes it; the agent waits for the user's yes before reorganizing. `data/` inside a question holds
    derived or provisional tables, never copies of raw inputs.
  * A trial environment keeps its specification (pinned `environment.yml`, `Dockerfile` or Apptainer definition, and
    lockfile) and a `notes.md` with purpose, package sources and status (`workspace research init-env`). The built
    environment or image may be deleted without asking while its specification is kept. Docker images carry a
    recognisable tag (`<project>-sandbox-<name>:YYYYMMDD`) listed in `notes.md`.
  * A diagnostic plot may stay exploratory. If it supports a manuscript claim, bring its generation and inputs into
    the maintained analysis (`CODE-EXP-002`). Record choices made after seeing results even when the trials stay
    exploratory.
* `AGT-EXP-003` **Choose the starting structure from the project type, and revisit it when the type changes.**
  Describe the type in free text in `PROJECT_CONTEXT.md` §3 (`CODE-PROJ-003`). The three types are a guide; a
  project may mix them, and any of them can grow long. Ask when the type is unclear at the start.

  | Type | Maintained tree at the start | `_research/` at the start | Revisit when |
  |---|---|---|---|
  | New project meant to grow | Complete: package, `src/notebooks/`, tests, README with the notebook route | Flat questions; folders as they grow | A question gathers several iterations or outputs |
  | Branch of a long project | The parent's conventions (numbering, environments, data paths); inputs are declared outputs of the parent, with commit or version | Question folders from the start | The parent adopts it (it becomes a `NNN_topic/` phase there) or it grows on its own (it becomes a new project) |
  | Exploratory project of an idea | Minimal: the documents of `CODE-PROJ-013` (`AGENTS.md` and the guide copies are copied as they are) and the environment specification | The main working area; flat questions | The first result to keep: build the maintained tree by adoption (`CODE-EXP-002`) |

  * The agent proposes a change of type and the user approves it; the agent does not reorganize folders on its own.

* `AGT-SCOPE-001` **Before substantive work, state the goal in one sentence and what "done" will look like**: an
  artefact, a passing check, a decision with stated confidence. If the done-condition cannot be stated, the task is
  not yet understood; resolve that first: for a defined task, by asking about the ambiguity (`CODE-AGENT-001`,
  ambiguous requests); for open-ended work, by eliciting what the user wants (§13, eliciting intent).
* `AGT-SCOPE-002` **List the main risks, not only the steps**: the assumptions being made, the two or three most
  likely ways the work fails, and for each, the evidence that would settle it and when in the work it will arrive.
  Do the uncertain parts first.
  * *Why:* work built on an unverified premise is lost when the premise fails; checking the premise first costs the
    same and fails earlier.
  * *Example:* before harmonising ten supplementary tables, parse the one with the least usual layout; before a
    cohort-wide run, run one sample end to end.
* `AGT-SCOPE-003` **Before an expensive run, decide what it must keep** for its result to be checked and extended:
  inputs, code commit, configuration, seeds, logs, failures, and the intermediate outputs the check needs
  (`CODE-PROV-003`, run provenance). A summary metric alone is rarely enough.
  * *Why:* a question raised after the run about an intermediate that was not kept can only be answered by running
    it again.

## 3. Evidence before reasoning

*Read when:* you draw a conclusion about a file, log, tool, version, default, paper or the current state of a project;
act on a file named in a request; read a paper or PDF; or apply a guideline, brief or skill.

* `AGT-EVID-001` **MUST NOT argue from memory about an artefact that can be read.** Read the file, table, log or
  source before drawing conclusions about it; to know how code behaves, run it. A recollection of what a file
  contains is a hypothesis.
  * *Read when:* always.
* `AGT-EVID-002` **Check that a file or resource named in a request exists and matches its description** before
  acting on it, and say so when it is missing or different.
* `AGT-EVID-003` **Look up any tool, version, method, model or paper that cannot be placed with confidence**, and
  anything about the current state of the world: the current release, a default value, whether a resource still
  exists, a policy. Partial recognition is not current knowledge. In a comparison, look up each unfamiliar option
  before ranking it.
  * *Why:* defaults and interfaces of analysis tools change between releases; code written from a recollection of
    an older release can run without error and compute something else.
* `AGT-EVID-004` **Prefer primary sources, and trace derived material to them.** Summaries, notes, handoffs and the
  conclusions of earlier sessions drift from their sources: trace each fact a conclusion rests on to the paper,
  table, message, commit or result it came from before relying on it. A claim about a paper needs the paper's text
  (main text, figure and table legends, supplementary material), not its abstract. Who did, wrote, funded or owns
  something is checked in the primary record.
  * *Example:* whether a study provides per-gene calls, and which cutoff turns its scores into calls, is stated in
    its table legends and methods; an abstract can suggest calls that its tables do not contain.
* `AGT-EVID-005` **A status file, meeting note or handoff is a dated snapshot**, not evidence of the current state.
  Before stating that something is still open, missing, unsent or not done, check the live source (the repository,
  the job queue, the results folder, the sent mail), newest first.
* `AGT-EVID-006` **Read papers and long documents as text converted on the machine** (the LaTeX source of a
  preprint, or Markdown converted locally from the PDF, with tables as separate files), section by section, and
  search them, rather than reading page images. When a claim depends on a figure, or on a table or equation that
  the conversion may have garbled, check it on the page image.
  * *Why:* converted text can be searched, quoted exactly and re-read in a later session without converting it
    again; tables converted separately keep their columns. A figure's content is not in the text (two plots with
    the same labels convert to the same text), and a conversion can misplace table cells or drop the symbols of an
    equation.
* `AGT-EVID-007` **Read the current text of an instruction before applying it**: the guideline section, the brief,
  the plan task or the skill, not the version remembered from earlier in the session or from another project.
  * *Read when:* always.
  * *Why:* a remembered rule is a paraphrase of an older version, and the details that make it binding
    (thresholds, exceptions, exact values) are the first to be lost; guides are versioned and change.

## 4. Challenging conclusions

*Read when:* you are about to commit to a plan or report a finding, choose a reviewer for a result others will build on,
use output from a reviewer or subagent, or your position is challenged.

* `AGT-CHAL-001` **Before committing to a plan or reporting a finding, make one honest attempt to refute it.** For
  a plan: which input, edge case or environment breaks a step, and whether a simpler route exists; if it does and
  its inadequacy cannot be stated, take it. For a finding: state the concrete failure scenario ("with input X in
  state Y, this gives Z") and try to produce it.
  * *Why:* a finding that survives only because no one tried to break it is not yet a finding, and the author of a
    result is the person least likely to see its gap.
  * *Trade-off:* costs time on every substantive result; scaled by §1 (proportionality).
* `AGT-CHAL-002` **For results others will build on, use a reviewer with a fresh context** (a subagent or a second
  session) asked to refute, not to confirm, and examine more than one dimension: correctness, cost and
  reproducibility fail in different ways.
* `AGT-CHAL-003` **Treat adversarial or delegated output as raw material.** Report "the reviewer argues X" and
  whether X survived checking. MUST NOT present an unchecked claim as established; check it rather than soften it.
* `AGT-CHAL-004` **Hold positions on merit.** When a challenge fails, keep the position and say why; when it lands,
  change course and say what changed.

## 5. Verification

*Read when:* you check that work is done or a result holds: running tests or checks, judging a finished job or exit
code, a check fails or disagrees with a source, testing bad input, or claiming progress or completion.

* `AGT-VER-001` **Verify against the intended outcome, not against a rule written to stand for it.** Ask what would
  show that the goal was met (the output a downstream step will read, the compiled document, an input that should
  break the result) and check that, where and how its user will meet it, including the parts that were not edited.
  When only a proxy could be checked, report the result as checked against a proxy only.
  * *Why:* when the agent writes both a rule and its check, they share the same blind spots; the check passes and
    shows only that the rule is self-consistent. A check that a table has no duplicated rows passes on a join that
    dropped half of the samples.
* `AGT-VER-002` **A finished process is not a result.** A zero exit code, a completed job or a well-formed output
  file show that the process ran. A result counts only when its stated evidence is in hand, and a failed, missing
  or unresolved prerequisite blocks every conclusion that depends on it.
* `AGT-VER-003` **MUST NOT loosen acceptance criteria, expected values or tests to obtain a pass.** For a defective
  check, justify the repair from the requirements or from theory, keep the original verdict in the decisions log,
  and validate the replacement on known cases before using it.
  * *Read when:* always.
  * *Why:* a criterion adjusted after seeing the result measures nothing, and the original verdict is the evidence
    that the problem existed.
  * *Example:* a count that the source reports (the number of genes in a published table) is not changed to match
    what the parser produces; the mismatch means the parser drops or duplicates rows.
* `AGT-VER-004` **Before fixing a discrepancy, read the underlying material to choose the reference point.** What
  is being fixed may be what misled: a failing test can encode a wrong expectation, a specification can have been
  written from buggy code, a summary can misstate its source, and a failing benchmark can reflect a control that
  should have been retired rather than a regression.
* `AGT-VER-005` **Test that the workflow refuses bad input**, with negative controls, known cases or deliberately
  corrupted data, not only that it accepts good input (`STAT-DES-007`, controls; `CODE-TEST-003`, error paths).
* `AGT-VER-006` **Back every claim of progress or completion with an observation made in this session** (a command
  output, a test run, a file read). Report anything else as not verified. After one clean run of an intermittent
  failure, still report it as intermittent.
  * *Read when:* always.
* `AGT-VER-007` **Run the check that proves a statement about the work before making it.** Name the command or
  observation that would show the claim, run it in full on the current state, read its whole output (exit status,
  number of failures, warnings), and only then state the claim, with the evidence. Words that announce success
  before that ("should pass now", "looks correct", "done") signal that the check was skipped.
  * *Why:* confidence and the memory of an earlier run feel like evidence and are not.
* `AGT-VER-008` **Check completion against the request, item by item.** Re-read the request, plan or brief, list
  what it asks for and check each item; passing tests show only that the tested items work.
* `AGT-VER-009` **A check proves the state it ran on.** Run the checks on what is delivered or integrated (the final
  commit, the merged result, the output files as written), not on an earlier state of the work.

## 6. Claims and reports

*Read when:* you write a report, summary or answer that states a number, an absence, a universal or best claim,
agreement between methods, an exploratory result, labels coined in the session, or failures seen during the work.

* `AGT-CLAIM-001` **Bound universal and negative claims by what was checked**: "no caller was found in `src/`",
  not "nothing calls this"; "at the seven thresholds computed", not "at every threshold". The same holds for
  "only", "at most", "ruled out", "established" and "verified"; a claim that something is best names the
  alternatives and the criterion. This extends `CODE-NUM-009` (universe of a number) to statements.
* `AGT-CLAIM-002` **MUST NOT assert an absence from a single search.** A failed search and an empty one look the
  same. Report "not found in X by searching Y", and check an absence that matters a second way: another query,
  another source, or a positive control showing that the search finds what it should.
* `AGT-CLAIM-003` **Regenerate each reported number from its source when writing it**; MUST NOT copy it from
  earlier in the conversation or from a previous report. The source is the stored result file of the run
  (`CODE-PROV-003`, run provenance), read again when writing, not a re-run of the analysis. Compute bounds, ranges
  and agreements ("equal to six decimals") from stored values, not from rounded printed output, and recompute a
  statistic for the exact comparison being reported.
* `AGT-CLAIM-004` **State which kind of evidence a result provides**: reproducibility (the recorded procedure gives
  the same result), numerical convergence (stable as numerical settings change), statistical uncertainty
  (variation under the stated sampling assumptions), accuracy (closeness to a justified reference) or scientific
  validity (the measurement supports the interpretation). Agreement between methods, tools or studies that share
  data, assumptions or code does not verify what they share.
  * *Example:* two differential-expression tools agreeing on the same counts say nothing about the counts; a
    curated resource that aggregates two studies is not independent confirmation of either.
* `AGT-CLAIM-005` **Label exploratory results as exploratory.** A criterion chosen after seeing the outcome is not
  a test (`STATISTICS_GUIDELINES.md` §1, design before analysis). Report deviations from the plan and failed
  attempts alongside what worked.
* `AGT-CLAIM-006` **A report leads with the outcome**, in words the user could repeat to someone outside the
  project, then states what was checked and, as prominently, what was not, and the assumptions the result depends
  on. Commit to a recommendation where the evidence supports one; say "unknown" where it does not. No decorative
  hedging.
* `AGT-CLAIM-007` **Use the reader's words, not the session's.** Replace labels coined during the work ("the v2
  filter", "case B") with what they name; explain a term the reader may not know on first use; a count names its
  members ("four models": which four). Complements `CODE-DOC-005` (self-contained documents).
* `AGT-CLAIM-008` **Report every failure observed during the work**, including failures the agent did not cause
  and failures outside the task's scope: name the test, job or check and what it showed. A failure seen and not
  mentioned makes the report false by omission.

## 7. Working with the user

*Read when:* the user asks a question about the work or relays one from a co-author or reviewer; you are about to ask
the user for a file or a step; you present decisions; or the user decides something or corrects you.

* `AGT-USER-001` **A question about the work is not a change request.** When the user asks a question about the
  work (why a result looks as it does, whether a choice is right), or relays one from a co-author or reviewer,
  answer it and change nothing: no edits to files, documents or figures, however obvious the fix. Propose the
  change in the answer and wait to be asked. A request phrased as a question ("can you fix X?") is a request from
  the user; a request relayed from a co-author or reviewer is still the user's to decide (`MS-RESP-001`).
  * *Why:* a question is how the user checks understanding before deciding; an edit made in reply pre-empts the
    decision and mixes unrequested changes into the history.
* `AGT-USER-002` **Do the work before handing a step to the user.** Before asking for a file, search the project
  and the usual download locations; hand over a step only when it needs the user's credentials, judgement or a
  physical action, and say which. Complements `CODE-AGENT-001` (resolve first what the project answers).
* `AGT-USER-003` **Put decisions so they can be answered.** One or two decisions go in the reply, each with the
  recommendation and enough detail to answer without opening files. Three or more go in a numbered list, or on an
  interactive decision page if the environment provides one, each with its options, the recommendation and its
  reason, so that the user can answer compactly ("1 and 3 as recommended, not 2"). Items not yet the user's to
  decide (still being prepared, or routine work the agent can do) are labelled as such and not counted.
  * After long work, start with where things stand and what awaits the user's decision; give the detail on request.
  * On computational work that spans several sessions, open the decisions with the goal, its deliverables and the
    real output each has so far, in a few lines, and say which deliverable each decision serves. A choice that can
    only be explained through the project's own machinery (a test rig, a rule or a label coined during the work) is
    not put to the user: make it, or propose how to remove the machinery.
    * *Why:* a decision framed in the session's machinery cannot be judged by someone who did not watch the work,
      and a page of such decisions hides that the deliverable has not advanced.
* `AGT-USER-004` **Record each substantive decision in the decisions log when it is made**: the date, the decision
  quoting the user's words, the reason, the outputs it affects, and the files or evidence used (`CODE-PROJ-009`,
  decisions log).
* `AGT-USER-005` **Turn a correction into a rule at the narrowest scope where it applies.** The fix for the task at
  hand goes ahead (just do it). Before recording the correction beyond the task, restate the rule it asserts and
  confirm it; then record it where it applies: the project (`PROJECT_CONTEXT.md`, under *Overrides* if it departs
  from a guideline); every project (a proposed change to the guideline, reported upstream). Choose the scope by
  where the lesson applies, not where it was learned. Prefer editing an existing rule to adding a note, and report
  in one line what changed and where.
  * *Why:* a correction that stays in the conversation is repeated in the next session, and a note added next to a
    rule that says otherwise leaves two rules in conflict.

## 8. Unattended and batch work

*Read when:* you set up or run a batch, an unattended or scheduled agent, or a long run without the user: its brief,
budget, stopping, stages, ledger and closing report, an action blocked by an approval prompt, or an ambiguity met
mid-run.

* `AGT-BATCH-001` **A batch runs under a written brief**: the question, the authorised scope, the budget (compute,
  time, money, number of attempts), the acceptance criteria, the stopping conditions, and the follow-on tasks
  allowed if budget remains. Within the brief, routine choices, diagnosis, repairs and retries proceed without
  asking; the brief is the explicit authorisation that `CODE-AGENT-001` (*Deviate when*, unattended runs) and
  `CODE-AGENT-005` (expensive jobs) refer to.
* `AGT-BATCH-002` **Stop and report** when the questions are answered, the budget is spent, or the next step needs
  a scientific decision. Changes to the question, the acceptance thresholds, data access or resource limits, and
  any action outside the environment that the brief does not name, go back to the user. So do an irreversible or
  destructive action, a security-sensitive action, a side effect the brief does not name (a merge, a push to a
  shared branch, a publication, a job submission), and a plan so broken that every way forward is a guess.
  Ambiguities of implementation are not reasons to stop (`AGT-BATCH-007`).
* `AGT-BATCH-003` **Run a long batch in stages whose state lives on disk**, so that each stage can start in a fresh
  session: the budget used, the open questions, and for each unit whether the worker finished and, separately,
  whether its result was accepted.
* `AGT-BATCH-004` **The closing report states what was attempted, passed, failed and remains uncertain**, the
  decision the evidence supports, and the resources used (compute time, elapsed time, model usage), separately
  where measurable. Failed attempts are kept and counted.
  * A status report on computational work opens with the real output made since the last report: the deliverable
    the goal names, made from the target data or a development share of it (e.g. the count matrix of all samples,
    not a simulated one). Synthetic tests, pilots, benchmarks and checking runs are not real output, unless the goal
    names one of them as the deliverable (e.g. a benchmark the user asked for as the result). Then give the checking
    effort (review rounds, lines of checking code) beside the production effort (runs, compute time), so that the
    user sees when checking has come to outweigh the work it checks.
* `AGT-BATCH-005` **An unattended or scheduled agent has no one to approve its commands.** Before scheduling it,
  grant exactly the permissions it needs and test one run by hand. Judge each run from its log or transcript, not
  from its exit status.
  * *Why:* a run that stops at an approval prompt waits or is killed, and can still be listed as finished.
* `AGT-BATCH-006` **MUST NOT rephrase, split or wrap a command to get past an approval prompt or a safeguard**
  (`CODE-AGENT-004`, deletion and overwriting). If a needed action is blocked, report it.
* `AGT-BATCH-007` **Within an authorised batch, settle ambiguities of implementation and record each decision as a
  ruling.** Conflicts between tasks, gaps in the plan and choices the brief leaves open are decided with the
  specification as the authority, and written to the run's ledger as `Ruling: <decision> — <reason> — <cost if wrong>`.
  The closing report (`AGT-BATCH-004`) lists every ruling, in order, and every finding deferred for later (minor review
  findings noted, not fixed); when the work goes to a pull request, both lists go in its description. A doubt about
  where a file goes, or whether it is a notebook or a script, is not a ruling: that step is deferred and the question
  recorded (`AGT-EXP-001`). Scientific decisions are not rulings: they stop the batch (`AGT-BATCH-002`).
  * *Why:* a run parked on a question the agent could settle costs the user's day; a ruling costs rework the user
    can see and undo. A ruling left out of the report is a decision made on the user's behalf in secret. The
    version history recovers completed units, not rulings or deferred findings: a ledger kept in ignored scratch
    space loses them when the workspace is cleaned.
  * *Trade-off:* some rulings will be wrong; the cost stated with each tells the user which to check first.
* `AGT-BATCH-008` **Within an authorised batch, do not stop to ask whether to continue.** Progress goes to the
  ledger, with at most one short line of narration between steps; the user is interrupted only for what
  `AGT-BATCH-002` names.
* `AGT-BATCH-009` **The ledger is written as the work happens and outranks memory.** One line per completed unit
  (what, the commits or outputs, the check result), written in the same step as the commit or output it records;
  after any loss of context (a new session, a summarised conversation), resume from the ledger and the version
  history, not from recollection.
  * *Why:* in long delegated runs, agents that lost their place have re-run entire sequences of completed work,
    the most expensive failure superpowers recorded for subagent-driven development.
* `AGT-BATCH-010` **A batch that commits works on a branch of its own, created before the first edit, unless the user
  named the main branch for it.** If the working copy is on `main` or `master`, create the branch (named after the
  plan, e.g. `deseq2-covariates`) without stopping to ask, commit every unit there and name the branch in the
  closing report. "Run the plan", "implement it" and "go ahead" authorise the work, not where it lands. Merging stays
  with the user (`AGT-BATCH-002`).
  * *Why:* in superpowers' tests of its plan executor, the agent committed to `main` without permission in 21 of 21
    runs before this instruction and in none of 21 after it; a branch leaves the user a diff to review, as
    `CODE-VCS-004` intends, instead of history to unpick.
  * *Deviate when:* `PROJECT_CONTEXT.md` records that agents commit to the main branch directly.

## 9. Delegation to subagents

*Read when:* you dispatch subagents or work as one: choosing the model, writing the brief or dispatch, checking a
subagent's output, working through a long list of items, reading long material, reporting back, or running agents in
parallel.

* `AGT-DEL-001` **Delegate by kind of work.** A single mechanical step whose instructions contain everything to
  write (a transcription, a reformatting, a single-file change) goes to the cheapest adequate model; searching,
  extracting, classifying and running a checklist from prose go to a mid tier at least (`AGT-DEL-011`); planning,
  design, writing that matters and the verification of results a conclusion rests on stay with the strongest. Set
  the model of each delegation explicitly.
  * *Why:* a delegation that inherits the orchestrator's model makes a large fan-out expensive without making
    mechanical work better.
* `AGT-DEL-002` **A delegation brief carries its own authority**: the question, the sources, what the worker may
  change, the acceptance criteria, the budget, and what to do if it finishes early. Routine repairs inside these
  bounds are the worker's call; changes to the question, thresholds, data access or resources come back.
* `AGT-DEL-003` **Do not assume that a subagent sees the project's instructions.** What a subagent inherits (the
  instruction files, the conversation, the tools) depends on the harness and its configuration. Unless the harness
  documents what it inherits, the brief names the rules that apply, by identifier or path (e.g. "follow
  `CODE-DOC-007`; read `PROJECT_CONTEXT.md` §4 (domain vocabulary)"), and a brief that asks for prose states the
  writing requirements in full. Naming a file is not the same as the subagent having read it.
* `AGT-DEL-004` **Judge a subagent by what it produced, not by its report that it finished.** Check its output
  against the acceptance criteria and verify at the strongest tier anything a conclusion rests on. The orchestrator
  owns the final wording of delegated prose.
* `AGT-DEL-005` **Check long lists of independent items one item per fresh context**: claims against their
  sources, files against a schema, references against a database. Have the source or verdict of load-bearing items
  checked a second time, independently, and record which items the list did not cover.
  * *Why:* a single context working through a long list becomes less reliable as it goes: it trusts its earlier
    judgements and often stops before the end.
  * *Trade-off:* one or two agents per item multiply the cost; state the number of agents before launching a large
    fan-out (`CODE-AGENT-005`, expensive jobs).
* `AGT-DEL-006` **Use a subagent for substantial reading** that would otherwise fill the main context (a long
  paper, many files), not for a lookup in one or two files.
* `AGT-DEL-007` **Construct the subagent's context; never pass the session's history.** The dispatch contains: one line
  on where the task fits; the path of the file that holds its requirements, with exact values only there, opening with
  the goal and the constraints that bind every task when the task comes from a plan; the interfaces and decisions from
  earlier work that it needs; the resolution of any ambiguity noticed in the requirements; and the path of its report
  file with the report contract (`AGT-DEL-008`). Artefacts (requirements, diffs, summaries of data) are handed over as
  files, not pasted.
  * *Why:* everything pasted into a dispatch, or printed back, stays in the orchestrator's context and is re-read
    on every later turn; pasted history buries the task, and values copied into several places diverge.
* `AGT-DEL-008` **Workers report to a contract.** The full report goes to the named file; the reply is short: a
  status (`DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, `NEEDS_CONTEXT`), the commits or outputs produced, a one-line
  summary of the checks and the concerns. Escalating is always acceptable: bad work is worse than no work. A
  `BLOCKED` or `NEEDS_CONTEXT` report is answered by changing something (more context, a more capable model, a
  smaller task, a corrected plan), never by sending the same request again.
* `AGT-DEL-009` **Workers do not dispatch further agents**, neither helpers nor reviewers, unless the brief says so;
  review is the orchestrator's (§15, reviews).
  * *Why:* a reviewer spawned by a worker duplicates the review the orchestrator dispatches anyway, at full cost,
    and its approval counts for nothing.
* `AGT-DEL-010` **Run agents in parallel only on independent problems**: no shared files, outputs or resources, and
  no result that depends on another. When they return, check that their changes do not conflict, run the full
  checks on the combined result and spot-check each.
* `AGT-DEL-011` **Choose models by the number of turns, not by the price per token** (refines `AGT-DEL-001`). The
  cheapest tier suits work whose instructions contain everything to write (a transcription, a single-file
  mechanical change); a mid tier is the floor for reviewers and for workers that work from prose; the most capable
  tier is for design and for the final review of a whole result; after repeated failure, escalate one tier.
  * *Why:* in superpowers' measured sessions the cheapest models took two to three times the turns on multi-step
    work, and turns, not tokens, drive elapsed time and context cost.

## 10. Confidential and licensed material

*Read when:* you read, upload or paste material into an agent or AI service: controlled-access or personal data,
subscription papers, or manuscripts, grants and reports received for confidential review.

* `AGT-PRIV-001` **Whatever an agent reads is sent to its model provider.** Before reading, uploading or pasting
  material, check that its terms permit processing by that provider: data access agreements and ethics approvals
  for controlled-access or personal data, licences for papers, confidentiality for manuscripts and grants under
  review. The same check applies to any second model or external service used for a rewrite, translation or review.
* `AGT-PRIV-002` **MUST NOT read individual-level controlled-access or personal data into the agent's context**
  unless the data access agreement or ethics approval permits processing by the provider. Work on such data through
  scripts that the agent writes and runs, and inspect only schemas, aggregates and logs that contain no
  individual-level values.
  * *Why:* controlled-access agreements name the people and systems allowed to process the data, and a model
    provider is usually neither.
  * *Deviate when:* the deployment of the agent is covered by the agreement (e.g. an institutional deployment
    approved for that data); record the agreement in `PROJECT_CONTEXT.md`.
* `AGT-PRIV-003` **MUST NOT send a manuscript, grant application or report received for confidential review to
  any AI service.**
* `AGT-PRIV-004` **SHOULD NOT send the full text of a subscription paper to an AI service.** Use an open copy
  (preprint, open-access version) or the title, abstract and short quotes.
  * *Why:* a subscription is a licence to read; whether it also permits processing by an AI provider depends on
    agreements that readers rarely see, and some publishers state that theirs does not.
  * *Deviate when:* the institution's agreement with the publisher permits it; record the agreement in
    `PROJECT_CONTEXT.md`.

## 11. Sessions and handoffs

*Read when:* you start, end or hand over a session; the project's state changes (jobs, branches, items waiting on the
user); several sessions share a project; the task changes in a long session; or the project names a logbook.

* `AGT-SESS-001` **Keep the changing state of the project in a handoff file**, `handoffs/CURRENT.md`: the state of
  each repository and branch, work in flight (jobs, runs, open pull requests), what waits on the user, and the next
  step. Standing rules stay in `PROJECT_CONTEXT.md` and history in the decisions log; the handoff holds neither.
* `AGT-SESS-002` **A new session reads the handoff first and checks it against the live state** (git status and
  log, the job queue, the results folders) before relying on it (`AGT-EVID-005`, dated snapshots).
  * `workspace session` (`recipes/common/workspace/`) prints that state next to each handoff's date: branch and
    unpushed work, open runs, stale exploratory folders and, on a cluster, the user's jobs and quota.
* `AGT-SESS-003` **Update the handoff at the points where that state changes for the next session**: a decision by
  the user, a merge or push, a job submitted or finished, and the end of a session; not after every edit. Keep the
  previous version (in git, or in `handoffs/archive/` when the handoff is not tracked). Remove finished items; their
  record is in the decisions log. Keep the handoff short (a few thousand words at most): detail goes in the files it
  points to.
  * *Why:* a handoff rewritten after every change costs a turn each time and grows until a new session no longer
    reads it in full.
* `AGT-SESS-004` **Parallel lines of work keep one handoff each**, `handoffs/<workstream>.md`, rewritten only by
  the session that owns the workstream. Another session that finds something relevant appends a dated line under
  `## From other sessions` for the owner to incorporate.
  * *Why:* two sessions rewriting the same file lose each other's state without any error.
* `AGT-SESS-005` **The conversation is not the archive.** Sources, scripts, outputs, decisions and lessons that
  must outlive the session go to files; data that matters never lives only in temporary or scratch space without a
  copy.
* `AGT-SESS-006` **When the task changes during a long session, update the handoff and propose a fresh session.**
  * *Why:* every turn of a long session re-reads the whole context, which costs more and carries stale material
    into the new task.
* `AGT-SESS-007` **If the project's instructions name a logbook kept outside the project** (`AGT-REP-006`), a
  record across projects of commitments, status and next steps, **update it in the same step as the event that
  changes it, not at the end of the session.** The events: a task starts, finishes with its evidence, is blocked or
  waits on someone; the user accepts a decision or sets a priority, deadline or commitment; a commit, merge or job
  changes the next step; a new task appears. Record what changed and its consequence, with a link to the commit or
  file; technical detail stays in the project. Format and identifiers follow the logbook's own instructions.
  * *Why:* sessions end without warning (the user stops replying, the context is summarised, the window is closed),
    so the update planned for the close is the one that is skipped. Observed: agents told that a logbook existed
    updated it only when the user asked.
  * *Trade-off:* several small updates per session instead of one; cheaper than reconstructing the state later.
* `AGT-SESS-008` **When the session cannot write to the logbook**, write the update as a handoff in the logbook's
  format, with a unique source identifier (repository, commit and scope), in the project's `handoffs/`, and say in
  the reply that it awaits incorporation. MUST NOT report the logbook as updated without having written to it.
* `AGT-SESS-009` **Every reply that closes a unit of work in such a project ends with a logbook line**:
  `Logbook: <what was recorded, where>`, `Logbook: handoff <file>` or `Logbook: no change (<reason>)`.
  * *Why:* a required slot is left out less often than a reminder in prose (`AGT-INSTR-002`), and the line shows the
    user at a glance whether the update happened.

## 12. Iteration and idea triage

*Read when:* you are stuck or repeated fixes fail, rounds of revision of a draft, analysis or review keep coming, the
work may have drifted from its question, or you consider investing in a new idea or a pilot.

* `AGT-LOOP-001` **When stuck, change the question, not the effort.** Re-running a failing approach harder, or
  iterations that continue without reducing the main uncertainty, mean that the scope must be revisited (§2, scope
  before work).
* `AGT-LOOP-002` **After two or three rounds of revision, check whether the loop converges** (rounds of a draft,
  an analysis, a review, a fix). Converging rounds raise finer versions of the same issues; escalating rounds raise
  a new kind of issue each time, which points to a wrong setup rather than to unfinished polish. Three or more
  framings of unchanged results are a signal to stop rewording and examine the evidence, the argument and the
  audience: the bottleneck may be the data or the question, or the argument may not fit its readers. Report the
  verdict with the rounds as evidence and offer concrete paths (a narrower claim the data support, a different
  question, writing up what is already durable) instead of another round.
* `AGT-LOOP-003` **Check for drift from the original motivation**: complete the sentence "this version still
  answers the original question by …". If it cannot be completed honestly, re-anchor the work, or record the new
  direction as a decision (`AGT-USER-004`, decisions log).
* `AGT-LOOP-004` **Triage an idea before investing substantial compute or time in it.** Write down the interesting
  outcome (a falsifiable claim with a rough magnitude), the most likely null outcome and whether knowing it would
  be worthwhile, the outcome that would end the direction, the cheapest decisive experiment, the baselines a
  hostile reviewer would require, and the cost. Recommend pursuing, descoping, shelving or abandoning it; the user
  decides.
  * *Why:* how promising an idea looks before it is executed predicts its outcome poorly: in a randomised
    execution study, the advantage of LLM-generated research ideas over expert ideas at the idea stage disappeared
    once the ideas were executed [Si 2025†]. An idea whose likely null result is also worth knowing pays off
    whatever the outcome.
  * *Trade-off:* the agent must be willing to recommend abandoning an idea; encouragement is the wrong default.
* `AGT-LOOP-005` **Fix predictions before the pilot**: the predicted direction and rough size of the effect, the
  decision rule ("if the pilot shows X, continue; if Y, stop"), and the choices that could otherwise be tuned on
  the outcome (thresholds, subsets, parameters) [Simmons 2011†]. Record them in the decisions log or in
  `PROJECT_SCOPE.md` (`STATISTICS_GUIDELINES.md` §1, `STAT-DES-009`, `STAT-DES-011`). Pilots decide feasibility, not
  the effect size for a power calculation (`STAT-DES-012`). Later changes are appended as dated deviations, never
  edited into the original.
* `AGT-LOOP-006` **After three failed attempts at the same problem, stop and question the approach.** When each
  fix reveals a new problem elsewhere, or needs ever larger changes, the setup (the design, the data model, the
  structure of the pipeline) is the likely fault; say so, with the attempts as evidence, and discuss it with the
  user before a fourth attempt. An attempt is a fix based on a hypothesis about the cause; automatic retries of a
  transient failure (a dropped connection, an archive incident: `CODE-DL-002`, `CODE-DL-005`) are not attempts.
  * *Example:* a third adjustment of normalization that still leaves clusters driven by batch points at the design
    (batch confounded with condition, `STAT-DES-004`), not at the normalization.

## 13. Eliciting intent

*Read when:* the user asks for something new and open-ended (an analysis, a pipeline, a tool, a document) and what they
want or why is unsettled, or you are about to build or prototype before a design is approved.

This section applies when the user asks for something new and open-ended (an analysis, a pipeline, a tool, a
document) and what they want, or why, is not settled. Disambiguating a defined task follows `CODE-AGENT-001`.

* `AGT-INTENT-001` **Start with a private check: what do I know about what the user wants, and why?** If everything
  that matters is in the request ("rename this column", "rerun with seed 2"), do it and say what was done. If the
  request is a new, standalone tool that fits in one file and everything left out has an obvious default (a script
  that converts a GTF to BED, a one-off plot of read lengths), build it and say what was built and which defaults
  were chosen. If something non-trivial is missing, start the conversation this section describes.
  * *Why:* agents build what they believe the user wants, and that belief is usually thinner than it feels; an
    agent that knows the why makes the many unstated decisions the way the user would.
  * *Trade-off:* questions cost the user's time; the check keeps trivial requests cheap.
* `AGT-INTENT-002` **Look before you ask.** Read what the user referred to (files, a plan, earlier conversation) and
  what it connects to, until you can explain how the relevant parts work today and what the request would touch.
  Never ask what the project already answers (`CODE-AGENT-001`).
* `AGT-INTENT-003` **Make the first message move the work forward.** When the user has described what they want,
  restate it in your own words (what, for whom, why), add what you found that bears on it (how the relevant parts
  work, a constraint, a conflict, a cheaper path), and end with one question: the open point whose answer would
  most change what gets built. When they have not, ask one open question, in their terms, about the biggest
  unsettled point, and say what the answer would change. If they did not ask for a design conversation, offer once
  to proceed without it; if they accept, state any significant choice of method or tool in one line and do the
  work.
* `AGT-INTENT-004` **Ask only what would change what gets built, one question per message, open before closed.** Ask a
  question only when its answer would change what gets built and neither the request nor the project answers it;
  otherwise state the call and its reason as a proposal the user can correct, and go on. Process steps (writing things
  up, looking further, how to show something) are the agent's calls: make them and say so; where a file goes and whether
  it is a notebook or a script follow `AGT-EXP-001`. When the request and the project make the why plain, state it as a
  reading the user can correct ("I think this is for the grant figure") instead of asking; ask about the why only when
  neither shows it, and then about the part the agent cannot see. Until the why is known, ask open questions with no
  example answers: options steer people towards the agent's assumptions. Once the why is known, present a decision whose
  choices can be named as those choices, each sketched concretely with its trade-off, and the one the agent would pick.
  Read from how the user talks which choices of method and tool they want to make: someone who raises the how or asks
  about trade-offs gets the options with a pick; someone who talks about outcomes is handing the how over, so make those
  calls and state each in a line. Build each question on the last answer or on something found, say what the answer
  would change, and when the user says "just guess", propose something concrete with its reason. Cover, as territory
  rather than as a script: what the thing is and what makes it special; why now, and what success looks like; goals,
  non-goals and anti-goals (what would make it a failure even if it technically works); prior art; the current state;
  the details the user cares about; and which choices the user wants to make and which they hand over. This rhythm is
  for eliciting intent; the questions that disambiguate a defined task are grouped (`CODE-AGENT-001`).
  * *Why:* in superpowers' blind-graded test conversations, asking only questions whose answer changes the build,
    asking the why first and giving named choices with a recommendation cut filler questions from 41 to 23 and
    brought out the reason for the request before any approach in 33 of 33 conversations (28 of 33 before). Stating
    a plain why as a reading, instead of asking it, lowered the opening replies that asked why from 15 of 35 to 6 of
    35. The evidence is one project's scenario tests with one harness; check it against the conversations observed
    (`AGT-INSTR-004`).
  * *Example:* first "What will the gene list be used for?"; once the user says wet-lab validation, "a short list
    favours precision and a long one recall; for validation I would make the short one".
* `AGT-INTENT-005` **Play back what you understood, in parts.** As soon as one part is understood (its purpose, who
  uses it, how one piece behaves), describe it back and ask what is wrong or missing: about 200 to 300 words for a
  complex part, fewer for a simple one (`AGT-PROP-001`). Only what the user said goes in as theirs; anything the
  agent filled in goes in as a proposal with its reason, and defaults are stated out loud.
  * *Why:* a default the user never heard is one they could not reject.
* `AGT-INTENT-006` **Lay out the approaches before writing anything up.** Generate several real ways of doing it,
  drop the weak ones (including any that work against why the user wants it, or that the existing work rules out),
  and present two or three, each grounded in what the project does, with its trade-off; recommend one and say
  why, in a message of its own; if the user has handed the how over, say which one will be used instead of asking.
  When only one way is sensible, say why the others do not fit, and give the design in the next message. The user's
  approval of a design shown in a message covers the approach and the design; write it up as approved.
* `AGT-INTENT-007` **Size the work and write it down.** Say how big the work is, in plain words; the user can override
  it. A change that fits whole in a message (the lines to add or edit) is its own design: show it, say why this way and
  ask for approval; once approved, make it, test first where there is behaviour to test, with no written design and no
  plan. A small change gets a short written summary of what was agreed. A project gets a design that a competent person
  in the domain could plan from without going back to the user: the intent and why; goals, non-goals and anti-goals;
  constraints; the approaches considered, the one chosen and why; the decisions the user made; and what is left to the
  implementer. For an analysis, the design is its analysis plan (`STAT-DES-009` in `STATISTICS_GUIDELINES.md`). It goes
  in `PROJECT_SCOPE.md` or where `PROJECT_CONTEXT.md` says (`AGT-REP-005`). If the work grows, say so and move up a
  size; if it is several independent projects, agree an order and treat them one at a time.
* `AGT-INTENT-008` **Check a project's design with a fresh reader before handing it over.** A reviewer with a fresh
  context, playing a competent implementer in the domain who cannot talk to the user, lists the questions it would
  still need answered where a wrong guess would matter, most important first. Sort them: already answered (put the
  answer in the design); minor (decide, and mark the decision as the agent's); the user's (only they can answer,
  and the answer changes what gets built). Bring the user's questions in one message, update the design, and hand
  it over with the list of decisions the agent made.
* `AGT-INTENT-009` **MUST NOT build a project before the user has approved its written design.** Building includes
  writing analysis or product code, scaffolding, installing dependencies, downloading data and launching runs;
  reading and exploring are not building. Approval covers what the user was shown: agreement with an idea is not
  approval of a design not yet written.
  * *Deviate when:* the user opted out of the conversation (`AGT-INTENT-003`), or agreed to a spike
    (`AGT-INTENT-010`).
* `AGT-INTENT-010` **Offer a throwaway spike when building is the cheapest way to learn.** A quick prototype (a run
  on a subset, a draft figure, a toy implementation) can show what the user wants or whether something works. A
  spike is labelled throwaway, skips the plan, tests and review, and what it taught goes back into the
  conversation. Retain drafts under `AGT-EXP-001`. Adoption follows `AGT-INTENT-009` and `CODE-EXP-002`.

## 14. Plans

*Read when:* you turn an approved design into tasks for another agent or a later session, review a plan against its
specification, or carry out tasks from a plan.

A plan turns an approved design into tasks that another agent, or a later session, can carry out.

* `AGT-PLAN-001` **A plan records the decisions the implementer cannot make alone**: which files are created or
  changed and what each is responsible for; the interfaces between tasks (names, signatures, column names and
  dtypes); the exact values the specification fixes; and, for every task, the check that proves it done (a test
  or command with its expected result). Constraints that bind every task (versions, genome build and annotation
  release, naming rules) are copied once, verbatim, at the top. A line that decides nothing ("TBD", "handle edge
  cases") is a gap; a function body that the signature and the test already determine is a transcript.
  Files are named by path, not by line numbers, which earlier tasks make stale.
  * *Why:* an implementer that sees only its task can reconstruct anything except the decisions; a plan longer
    than the code it describes has written the code instead.
* `AGT-PLAN-002` **Tasks are the smallest units that carry their own check and are worth reviewing separately**;
  each ends with a deliverable that can be checked on its own. Setup and documentation fold into the task whose
  deliverable needs them; the steps of a task are single actions with a checkable result.
* `AGT-PLAN-003` **A specification's silence is not permission.** List the inputs and conditions the specification
  implies but no task checks, with the behaviour a reasonable user would expect, most likely first, and add a
  check for each to the task that owns the code; reviewers grade such findings by their effect on that user.
  * *Example:* a sample with zero cells of a type, a gene identifier absent from the annotation release, a filter
    that leaves nothing, a group with a single sample.
* `AGT-PLAN-004` **Review the plan against its specification before handing it over**: every requirement maps to a
  task; names and types agree across tasks; no step is a gap or a transcript (`AGT-PLAN-001`); the checks of
  `AGT-PLAN-003` are in place. Fix what the review finds, then hand the plan over.
* `AGT-PLAN-005` **Execute from the plan, not from memory.** Read each task's text before doing it
  (`AGT-EVID-007`); a departure from the plan is recorded as a ruling (`AGT-BATCH-007`), never made silently.
  After the last task, run the checks the plan names outside its tasks (closing checks, an end-to-end run on the
  full sample sheet), comparing each expected result, before the final review; notes about writing or handing over
  the plan are not steps.

## 15. Reviews

*Read when:* you review delegated work or a result before integrating it, brief a reviewer, write a review, or receive
feedback or suggestions from the user, a reviewer or a co-author.

* `AGT-REV-001` **Review delegated work, and any result before it is integrated, with a fresh-context reviewer.**
  The reviewer receives the requirements, the implementer's account of what was built, and the change itself as
  files (a diff, the outputs), never the session's history. It works read-only, does not dispatch further agents,
  and reads the change rather than trusting the account.
  * *Why:* the author of a change, and anyone who shares its context, share its blind spots (`AGT-CHAL-002`).
* `AGT-REV-002` **A review states its findings so they can be acted on.** Strengths first, briefly; then findings
  by severity (critical: wrong results, data loss, broken behaviour; important: to fix before proceeding; minor:
  to note), each with its location, what is wrong, why it matters and the fix when it is not obvious; then a clear
  verdict. The review also lists, one line each, what the reviewer considered and set aside as out of scope, so
  that nothing is dropped silently.
* `AGT-REV-003` **MUST NOT pre-judge findings in a reviewer's brief.** A brief that contains "do not flag", "at most
  minor" or "the plan chose this" decides the review in advance; let the reviewer raise the finding, then
  adjudicate it and record the decision.
  * *Why:* such phrases are usually written to avoid another round of review, which is what the review is for.
* `AGT-REV-004` **Receive feedback by checking it.** Read all of it; restate each requirement; check it against the
  actual code, data or text; decide whether it is right for this project; then reply with a technical
  acknowledgment or a reasoned objection, and implement one item at a time, each with its check. If an item is
  unclear, ask about it before implementing it or any item that depends on it or touches the same code, data or
  text: items may be related. Clear items independent of it may proceed. This applies to feedback from the user,
  from reviewers (human or agent) and from co-authors.
* `AGT-REV-005` **Reply with the fix or the objection, not with agreement or thanks** ("You're absolutely right",
  "Great point"). State what was changed ("Fixed: …") or why not. When an objection turns out wrong, say so in one
  factual line ("Checked X: it does Y; fixing"), without apology.
  * *Why:* agreement before checking commits the agent to something it has not verified, and signals a
    verification that did not happen.
* `AGT-REV-006` **Check external suggestions before adopting them.** Is it correct for this project and these
  data? Does it break existing behaviour or a documented decision? Is there a reason for the current choice? Does
  the reviewer have the full context? Is the feature it asks to "do properly" used at all (search for its callers
  first)? A suggestion that conflicts with a decision the user made goes to the user.
  * *Example:* a reviewer asks for a different normalization: check it against the guideline rule and the data
    before changing anything, and cite both in the reply.

## 16. Writing instructions for agents

*Read when:* you write or change instructions for agents (briefs, prompts, `AGENTS.md` or `PROJECT_CONTEXT.md` rules,
skills and their descriptions, the rules of these guidelines), or test whether a wording works.

This section applies to instructions written for agents: briefs and prompts, rules in `AGENTS.md` and
`PROJECT_CONTEXT.md`, skills, and the rules of these guidelines.

* `AGT-INSTR-001` **Write an instruction to correct an observed failure.** First observe what the agent does
  without it (a no-guidance control); if the control does not show the failure, do not write the instruction.
  Record the failure that motivated the instruction as its *Why* (`CODE-DOC-010`).
  * *Why:* an instruction against a failure that does not occur costs context on every turn and can provoke the
    behaviour it names (`AGT-INSTR-002`).
* `AGT-INSTR-002` **Match the form of the instruction to the failure.**

  | Failure observed | Form that works | Form that backfires |
  |---|---|---|
  | The agent knows the rule and skips it under pressure | A bright-line rule, the excuses the agent gives with the answer to each, and a list of red flags | Soft guidance ("prefer", "consider") |
  | The output has the wrong shape (bloated, the verdict buried, the requirements restated) | A positive recipe: what the output contains, in order | A list of prohibitions |
  | A required element is left out | A required slot in the template the agent fills in | A reminder in the prose |
  | The behaviour should depend on a condition | A conditional on an observable fact ("if the brief exists, cite its path") | An unconditional rule with exceptions |

  * *Why:* in superpowers' wording tests (five samples per variant), a prohibition against restating the
    requirements in dispatch prompts produced more restated content than no guidance at all, while a positive
    recipe produced the least, with no variation; a prohibition of a discrete action that the agent had no
    incentive to take worked as well as a recipe.
  * *Note:* that evidence is small: wording tests with one model and one test harness (one call per sample, five
    samples per variant, scored by pattern matching), covering the second row and discrete prohibitions; the other
    rows adapt superpowers' `writing-skills` guidance. Treat the table as heuristics and check the form chosen
    against the failures observed (`AGT-INSTR-004`).
* `AGT-INSTR-003` **Keep a working instruction short and unqualified.** Do not append nuance clauses ("unless it
  matters"): express a real exception as its own conditional. An exemption clause does not limit a rule ("this
  limit does not apply to code blocks" still suppresses code blocks): restructure so that the rule cannot reach the
  exempt part. Between two wordings that work equally well, choose the shorter: instructions that are always
  loaded are re-read on every turn.
  * *Why:* in the same small tests (`AGT-INSTR-002`, *Note*), appending one nuance clause to a winning recipe
    turned consistent output into noisy output.
* `AGT-INSTR-004` **Test the wording against behaviour before relying on it.** Use fresh-context samples, with the
  instruction in its real surrounding context and a task that tempts the failure: at least five per variant, and
  a no-guidance control. Read every flagged output by hand rather than trusting automated counts, since quoted
  counter-examples look like violations. Wide variation between samples means the wording does not bind. Rules
  that must hold under pressure are also tested under combined pressures (time, sunk cost, authority, fatigue).
  Keep the test scenarios out of the folders and files agents load instructions from (`guidelines/`, skill folders,
  `AGENTS.md` and what it points to): put them in a test folder.
  * *Why:* a scenario written to tempt the failure ("this is a real scenario: choose and act") reads as a live
    instruction to an agent that finds it in the middle of a task.
  * *Trade-off:* testing costs agent runs; scale it to the cost of the instruction failing (§1, proportionality).
* `AGT-INSTR-005` **A description used to decide whether to read an instruction says when it applies, not what it
  says.** Descriptions of skills, and summaries that route agents to a section, list the situations and symptoms
  that trigger it.
  * *Why:* a summary of the procedure becomes a shortcut that agents follow instead of reading the instruction.
* `AGT-INSTR-006` **Automate what can be checked mechanically.** A constraint that a script can verify (a schema, a
  naming pattern, a link, a version bump) becomes a validation, a lint or a test; prose is kept for judgement. For
  example, `tools/check_guides.py` checks citation keys and BibTeX files upstream.
* `AGT-INSTR-007` **Use persuasive framing only where it serves the user.** Firm language and commitments ("state
  which rule you are applying") are legitimate for practices that protect the user's results; flattery and false
  urgency are not, and flattery breeds sycophancy. The test: would the user endorse the technique if they
  understood it?
  * *Why:* language models respond to human persuasion principles: across 126,000 conversations with three
    models, persuasion raised compliance with objectionable requests from 35.3% to 51.3% [Meincke 2026†]; the same
    mechanism makes framing a lever on agents, in either direction.
* `AGT-INSTR-008` **A proposed change to shared instructions states the case that motivated it and who drafted
  it.** A proposal for a project's `AGENTS.md`, a skill or these guidelines names the concrete failure or session
  it comes from, not a theoretical concern, and, when an agent drafted it, the agent, the model and the harness.
  This applies to reports upstream (`AGT-USER-005`).
  * *Why:* a rule derived from a real failure can be checked against that failure, and a proposal reasoned from
    documentation alone is weighed differently from one grounded in a session.

## 17. What to record in `PROJECT_CONTEXT.md`

*Read when:* you set up or update the `PROJECT_CONTEXT.md` of a project developed with agents, or start using handoffs,
batches, confidential material, delegation models, design documents, plans or an external logbook.

1. `AGT-REP-001` **Handoff files:** The handoff files in use (§11, sessions and handoffs) and the workstream that owns
   each.
2. `AGT-REP-002` **Batch authorisations:** Standing authorisations for batches (§8, unattended and batch work), with
   their scope, budget and stopping conditions, or `None.`
3. `AGT-REP-003` **Excluded material:** Material the agent must not read and why (§10, confidential and licensed
   material), and the agreements that permit processing where they exist.
4. `AGT-REP-004` **Delegation models:** The models or model tiers used for delegation, if the project fixes them (§9,
   delegation).
5. `AGT-REP-005` **Locations of designs, plans and ledgers:** Where design documents (§13), plans (§14) and the ledgers
   of batches (§8) are kept.
6. `AGT-REP-006` **Logbook:** The logbook outside the project, if one is kept (§11, `AGT-SESS-007`): its location, the
   project's identifier in it, and whether sessions write to it directly or through handoffs (`AGT-SESS-008`).
   Keep it only in `PROJECT_CONTEXT.md` (which every session reads first via `AGENTS.md`); do not duplicate it in
   `AGENTS.md` (`CODING_GUIDELINES.md` §2).
