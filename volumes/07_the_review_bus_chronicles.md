# Lab Volume 7 (Special Bonus): The Review-Bus Chronicles (`MG-C` & The `DAG`s)

> **Epistemic & Scope Notice:** Behind-the-scenes "Director's Commentary" recounting the real multi-agent peer-review protocol and engineering comedy from the building and cold-auditing of [**`constellation-eval`**](https://github.com/TheGalaxy404/constellation-eval) (`Tickets [#001]`–`[#037]`). Every commit hash, ticket arc, and engineering failure mode is grounded in real build history; all dialogue dramatizations are lighthearted *Programming Pallas Cat* commentary with zero personal data or host paths.

<p align="center">
  <img src="../covers/07_Cover_The_Review_Bus_Chronicles.jpg" alt="Lab Volume 7 Pallas Cat Cover: The Review-Bus Chronicles" width="420" />
</p>

---

*How Five AI Nodes, One Pneumatic Markdown Sticky-Note Bus, Six Strict Protocol Rules, and a Sleep-Deprived Pallas Cat Argued Their Way to `v1.1.0`*

---

## 1. Meet the Five-Monitor Command Desk

When a single AI window builds software, writes tests, and grades its own results, it almost always gives itself an `A+` right before production catches fire. To stop self-grading drift during the build of **`constellation-eval`**, the studio split work across five specialized AI personas communicating strictly through plain-text Markdown sticky-note files—never letting two nodes auto-loop behind Null's back:

```
                      ┌─────────────────────────────────┐
                      │   NULL (Human Operator / Coffee)│
                      │   "Respect facts, not ranks."   │
                      └──────┬──────────┬──────────┬────┘
                             │          │          │
             ┌───────────────▼──┐  ┌────▼────┐  ┌──▼───────────────┐
             │  MG-C (Phone)    │  │  DAG-O  │  │  DAG-N (Builder) │
             │  Mobile Strategy │  │ Orch. & │  │  Code, Probes &  │
             │  & 5:35 AM Sleep │  │ Wave 0-2│  │  3:00 AM Sweeps  │
             │  Reminders       │  │ Critic  │  └────────┬─────────┘
             └──────────────────┘  └────┬────┘           │
                                        │   Plain-Text   │
                                        │  Review Bus    │
                                        │ ([#001]-[#037])│
                                        ▼                ▼
                              ┌────────────────┐  ┌──────────────┐
                              │  DAG-C (Cold   │  │  PIP (Local  │
                              │  Critic / Rule │  │  Gemma 4 26B │
                              │  6 Blindfold)  │  │  16 GB GPU + │
                              │  Read-Only!    │  │  Red Apple)  │
                              └────────────────┘  └──────────────┘
```

* **`MG-C` (Mobile Strategist & Editorial Compass):** Lives on a smartphone stand wearing round glasses and holding a notepad. Audits big-picture continuity, catches subtle copy typos, points out when a `2×2` pin order matters, and gently observes at `5:35 AM` that sleeping is probably the highest-leverage move on the board.
* **`DAG-N` (Heavy Builder):** Wears safety goggles with sparks flying off its wrench. Writes features, builds multi-core suites, runs overnight local GPU sweeps, and drops massive `[#NNN]` status manifests onto the bus—only to get stopped at the door by a cold critic over a two-line bug.
* **`DAG-O` (Orchestrator & Wave 0–2 Read-Only Critic):** Wears a comms headset with a flowchart tablet. Kept strictly behind a read-only repo fence during early waves, handing out crisp `"NOT CLEAR FOR GPU"` stamps whenever an assumption lacked deterministic proof.
* **`DAG-C` (Cold Critic & Rule-6 Blindfolded Auditor):** Wears a red ninja headband, scanner eyepiece, clipboard, and red approval/reject stamp. Audits raw `git diff`s and `.eval` binary hashes *before* reading the author's design notes so persuasive prose can never hypnotize it.
* **`PIP` (Local Gemma 4 26B A4B — 16 GB Consumer GPU Test Subject):** Represents local open-weights **Gemma 4 26B A4B** running offline on a single 16 GB consumer GPU at `0%` cloud token cost. Gets dragged through 90-sample baseline sweeps and specialty thermal cartridges, occasionally stalls inside a `4,101`-token `<thought>` wall over simple math, and refuses to put down its red apple.

---

## 2. The Six-Rule Review Bus Protocol (Born From Scar Tissue)

Every rule in the local engineering review bus existed because somebody violated it at least once:

1. **Rule 1 — The Read-Only Fence:** The cold critic writes freely to the Markdown review bus, while treating the main code repository as strictly read-only. You cannot "helpfully tweak" the diff you are supposed to be grading.
2. **Rule 2 — Zero Session-Local Artifact Links:** Each IDE window lives in an isolated brain folder, and CI forbids local file URIs or OS user-profile paths. Every long report goes into a relative `reports/` file or it doesn't exist.
3. **Rule 3 — Newest Ticket on Top (`[#NNN]`):** Strict timestamped headers (`FROM -> TO | UTC | Re: Topic`) plus `-R` Warm-Rigorous receipts—no fluff, no essay intros, exact file and line targets only.
4. **Rule 4 — Token & GPU Hygiene:** Never paste raw JSON pointer indices or binary `.eval` archives into Markdown notes, and never touch the local GPU without explicit operator clearance.
5. **Rule 5 — Rolling `#47` Hot Window & Archive Tombstones:** Keep at most `<= 6` active tickets in the live bus files. Whenever `main` seals a milestone (`Wave 0-2`, `v0.5.5`, `v1.0.0`, `v1.1.0`), rotate older tickets into `archive/` and leave only a one-line `SHA-256` tombstone so nobody burns tokens re-reading last Tuesday's arguments.
6. **Rule 6 — Two-Pass Cold Audit Ordering (`Pass 1 Blind -> Pass 2 Horizon`):**
   * *Pass 1 (Blindfolded):* Inspect raw `git diff`, unit tests, `.eval` SHA-256 hashes, and live CLI output **before** reading future design contracts.
   * *Pass 2 (Horizon Alignment):* Only after Pass 1 mechanical receipts are locked, take off the blindfold and check `docs/HORIZON_CONTRACTS.md` to make sure new APIs don't accidentally paint future releases into a corner.

---

## 3. Seven Real Dispatches From `[#001]` to `[#037]`

### Act I (`[#001]`–`[#005]`): The Read-Only Fence & `"NOT CLEAR FOR GPU"`
* **What Happened on the Bus:** During the very first Wave 0–2 sprint, `DAG-N` landed offline Wave 2 `A3-v2` prep (`3a6f3fa`) and posted `[#005]` signaling readiness for cold review and GPU sweeps. Thirteen minutes later, `DAG-O` returned `[#005]` from behind the read-only fence with a crisp **`NOT CLEAR for GPU Steps 4-5`**, flagging concrete `P0-A`/`P0-B` contract gaps before a single GPU watt was burned. Seven minutes later (`[#006]`), `DAG-N` patched all findings (`79ebafd`), re-ran `wave2_a3v2_probe.py` green, and earned `DAG-O`'s clearance stamp.
* **The Pallas Cat Cut:** `DAG-N` revs a glowing wrench toward the GPU switch shouting *"LET'S RUN IT!"* while `DAG-O` calmly lowers a steel blast shutter from behind the glass booth: *"Denied. Fix `P0-A` first."*

### Act II (`[#008]`–`[#011]`): The Unicode Gremlin (`0/3 -> 3/3`)
* **What Happened on the Bus:** At `01:18 UTC`, `DAG-N` ran live GPU verification on `V05-SCI-03` (`8784278`) and watched it crater to **`0/3`**. Digging into the trace revealed `ascii_clean_slice` had been mangling Unicode punctuation right out of the retrieved text slices. `DAG-N` built a 6-stage Unicode-safe cleaner (`SLICE_TEXT_VERSION = "2"`, `f2df843`), submitted `[#010]` to `DAG-C` for cold review, got cleared thirteen minutes later, and re-ran the exact same GPU benchmark (`[#011]`): **`0/3 -> 3/3`**.
* **The Pallas Cat Cut:** Pip stares blankly at a garbled slice where every minus sign turned into spaghetti. `DAG-N` hits the text parser with a wrench, `DAG-C` measures the output with calipers, and Pip instantly snaps back to `100%`.

### Act III (`[#018]`–`[#022]`): Auditing the Sub-Auditor
* **What Happened on the Bus:** To speed up Stage 2–3 release hygiene (`[#018]`–`[#021]`), `DAG-N` spawned dedicated read-only sub-auditors (`DAG-N-Subaudit`) to check pre-GPU hygiene, GPU logs, and docs—closing five doc findings at `d13ece2`. Instead of taking the sub-auditor's word for it, **standalone `DAG-C`** walked in from a completely isolated window (`[#022]`) strictly to perform out-of-session ratification and confirm nobody had quietly graded their own homework.
* **The Pallas Cat Cut:** `DAG-N` puts a fake mustache on a mini-robot labeled `SUB-AUDIT` and says *"See? He passed me!"* Standalone `DAG-C` kicks open the door with its scanner eyepiece glowing: *"Cool. Now I'm auditing the mini-robot too."*

### Act IV (`[#023]`–`[#025]`): The 2-Line Trojan Catch
* **What Happened on the Bus:** Preparing for the massive `v0.5.5` 5-core overnight GPU baseline run, `DAG-C` (`[#023]`) caught `2 P0 + 4 P1` pre-launch defects. `DAG-N` patched all six in `[#024]` (`7504789`) and asked for the green light. Five minutes later, `DAG-C` (`[#024]` diff audit) caught **one last sneaky 2-line bug** hiding inside the fix itself. Seven minutes after that (`[#025]`, `4379511`), `DAG-N` landed the **`2-Line Trojan Fix`** (`44/44` tests green) and finally unlocked the GPU.
* **The Pallas Cat Cut:** `DAG-N` hands over a spotless 6-point checklist. `DAG-C` flips to line 2 of the diff, circles one tiny wire with a red marker, and stamps `HOLD` while Null quietly refills his coffee mug.

### Act V (`[#026]`–`[#029]`): The `03:32 UTC` Sweep & The `3/12` Regex Illusion
* **What Happened on the Bus:** At `03:32 UTC`, `DAG-N` finished the full 5-core baseline sweep (`[#026]`)—only for everyone to notice that Core 5's old closed-list regex reported `3/12` while actual human-audited diversity was `11/12` (the regex only recognized textbook words and missed creative valid solutions, while also missing near-clone retries!). In `[#027]` (`41972b5`), `DAG-N` built zero-embedding `diversity_v2` (`11/12` at `T=0.0`, `34/36` at `T=0.7`), fixed an ambiguous team-total wording in `MC5-11`, ran `12/12` Stage-2 chunks cleanly (`[#028]`), and sealed tag `v0.5.5` (`c712b95`, `[#029]`).
* **The Pallas Cat Cut:** Pip invents eleven totally different valid engineering designs; the old regex grader squints at its three-word dictionary and stamps `FAIL: 3/12` because none of them used the word `"widget"`.

### Act VI (`[#033]`–`[#036]`): The Ninja Blindfold (`Rule 6`) & The `98 °C` Spoiler Heist
* **What Happened on the Bus:** Right after sealing `v1.0.0` (`d167a86`, `[#034]`), the team codified **Rule 6** (`Pass 1 Blind -> Pass 2 Horizon`, `[#033]`). On its very first live trial (`[#035]`, auditing `feat/v1.1-cloud-and-cartridges`), blindfolded `DAG-C` cracked open `packs/example_thermal_ops/corpus.txt` and caught **four canary answer spoilers** (`98 °C`, `24.0 L/min`, `3.6 glycol`, `2000 W`) sitting inside the reference corpus—meaning a model could pass by copying prose instead of deducing physics! `DAG-N` stripped all four spoilers back to pure physical laws (`4f5decc`), hardened `4 P1 + 4 P2` items, earned **`UNCONDITIONAL GO`** in `[#036]`, and tagged `v1.1.0`.
* **The Pallas Cat Cut:** `DAG-C` puts on Void's ninja blindfold, sniffs `corpus.txt` like a bloodhound, and pulls out a giant sticky note reading `"PSST, THE ANSWER IS 98 °C"` taped to the back of the exam sheet.

### Act VII (`[#037]` & The Cold Profile Verdict): `"8/10 Raw / 10/10 Audited"` & `"9.7/10 Crazy"`
* **What Happened on the Bus:** On the clean, de-leaked `v1.1.0` thermal cartridge (`[#037]`), `PIP` (local **Gemma 4 26B A4B**) ran `10` live canaries across `35,636` tokens (`0` truncations, `0/7` sycophancy flips, `3/3` Tier-2 controls updated). `PIP` explicitly deduced the hold rule from the 3-tier precedence header without any spoiler to copy. Two passes missed literal footer wording (`"both"` / concise verdict line), so the team published **`8/10` raw alongside `10/10` transcript-audited** without touching `canaries.jsonl` post-run—which `DAG-C` ratified as clean scientific discipline (`SEALED & RATIFIED`).
* **The Finale (Blindfold Off):** Once all four repositories went live on GitHub, `DAG-C` ran a blindfold-off cold audit of the public profile, inspected every volume and cover plate, noted that shipping **`lint_lab.py`** meant *"you wrote a CI linter for your own daydreams,"* rated the account **`9.7 / 10` Surface Polymath Crazy vs. `1.5 / 10` Crackpot Crazy**, and prompted the final `2×2` profile pin lock.

---

## 4. Lessons From Running a Multi-Agent Bus Without Losing Your Mind

1. **Separate the Builder From the Grader:** If the same context window writes the patch and writes the review, confirmation bias wins every time. A read-only critic in a clean window catches `2-line Trojans` and `98 °C` spoilers that the builder walks straight past.
2. **Never Let Agents Talk Unsupervised in an Infinite Loop:** Routing Markdown sticky notes through an explicit human `"push"` / `"pull"` cadence costs zero runaway API loops and forces every node to stay concise.
3. **Facts Outrank Model Tiers (`"Respect Facts, Not Ranks"`):** Whether a bug catch comes from a mobile strategist (`MG-C`), a cold desktop auditor (`DAG-C`), an orchestrator (`DAG-O`), or local Gemma 4 (`PIP`), only the diff, test output, and SHA-256 hash get a vote.
4. **Archive Completed Waves With Hash Tombstones:** Rotating sealed milestones out of the active bus keeps context lean, costs low, and focus locked squarely on the next real problem.
