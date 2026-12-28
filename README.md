# Programming Pallas Cat — Sandbox & Theory Lab (`pallas-sandbox-lab`)

[![Lab Linter CI](https://github.com/TheGalaxy404/pallas-sandbox-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/TheGalaxy404/pallas-sandbox-lab/actions/workflows/ci.yml)
[![License: CC BY 4.0](docs/badges/license-cc-by-4.svg)](LICENSE)
[![Scope: TRL 1-2 Sandbox](docs/badges/trl-conceptual.svg)](#future-season-arcs-4-deep-dive-volumes)

**Six deep-dive conceptual volumes previewing future *Programming Pallas Cat* seasons—plus a Special Bonus "Director's Commentary" volume** chronicling the real multi-agent review bus (`MG-C`, `DAG-N`, `DAG-O`, `DAG-C`, and `PIP`) behind `constellation-eval`.

> **Epistemic & TRL Boundary:** Every volume in this repository is a **conceptual architecture or speculative `/sandbox` & `/theory` thought experiment (`TRL 1–2`)**, kept strictly separate from the empirical, code-verified benchmarks in [**`constellation-eval`**](https://github.com/TheGalaxy404/constellation-eval). All personal, biographical, workplace, and cognitive material has been excluded and verified by automated CI ([`scripts/lint_lab.py`](scripts/lint_lab.py)).
>
> **Origin & Reading Note:** Early crisis-simulation volumes (such as Volume 2) began as interactive AI crisis case studies generated natively inside Google Search AI Mode under hard constraints, paired with automated post-run examiner breakdowns of reasoning patterns and blind spots. Moving those workflows into a standalone chat app—where those tracking loops did not exist—prompted building the portable plain-text Markdown skill and ledger architecture now published in [`centaur-skills`](https://github.com/TheGalaxy404/centaur-skills) and verified empirically in [`constellation-eval`](https://github.com/TheGalaxy404/constellation-eval).

---

## Future Season Arcs (6 Deep-Dive Volumes + 1 Special Bonus)

Each dense volume is sized as its own standalone future comic season:

<table>
  <tr>
    <td align="center" width="50%">
      <a href="volumes/01_silicon_and_thermal_physics.md">
        <img src="covers/01_Cover_Silicon_And_Thermal_Physics.jpg" alt="Lab Volume 1: 2.5D Silicon and the Thermal Needle" width="320" /><br />
        <b>Lab Vol. 1: 2.5D Silicon &amp; The Thermal Needle</b>
      </a><br />
      <sub>Disaggregated 2.5D chiplets, phonon bridges, microchannels, photonic O-E-O limits, and etched-opcode cores (~100 KB).</sub>
    </td>
    <td align="center" width="50%">
      <a href="volumes/02_tactical_sandboxes_and_inversions.md">
        <img src="covers/02_Cover_Tactical_Sandboxes_And_Inversions.jpg" alt="Lab Volume 2: Tactical Sandboxes and Systemic Inversions" width="320" /><br />
        <b>Lab Vol. 2: Tactical Sandboxes &amp; Inversions</b>
      </a><br />
      <sub>Synthetic Level 5/5+ crisis simulations, deadlock matrices, proxy-variable cascades (<i>Octal Protocol</i>), and anti-Goodhart governance (~52 KB).</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="volumes/03_11d_cosmology_and_info_physics.md">
        <img src="covers/03_Cover_11D_Cosmology_And_Info_Physics.jpg" alt="Lab Volume 3: 11D Cosmology and Information Physics" width="320" /><br />
        <b>Lab Vol. 3: 11D Cosmology &amp; Info Physics</b>
      </a><br />
      <sub>Speculative <code>/theory</code> thought experiments: 11D toroidal manifolds, Bekenstein bounds, quasi-stars, and 3 cosmic diagrams (~82 KB).</sub>
    </td>
    <td align="center" width="50%">
      <a href="volumes/04_the_friction_paradox.md">
        <img src="covers/04_Cover_The_Friction_Paradox.jpg" alt="Lab Volume 4: The Friction Paradox" width="320" /><br />
        <b>Lab Vol. 4: The Friction Paradox</b>
      </a><br />
      <sub>Velocity vs. intent, Liouville &amp; Landauer irreversibility, "Pine vs. Oak" context economics, and BYO-VRAM / detached-critic UX (~20 KB).</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="volumes/05_grounded_ai_architectures_and_self_training.md">
        <img src="covers/05_Cover_Grounded_AI_And_Self_Training.jpg" alt="Lab Volume 5: Grounded AI Architectures and Self-Training Tradeoffs" width="320" /><br />
        <b>Lab Vol. 5: Grounded AI &amp; Self-Training</b>
      </a><br />
      <sub>Self-training upsides vs. model collapse, 6-Gen bottom-up physics-grounded collectives, 4-Phase sacrificial triage, <code>O.C.R.E.</code> loops, and <code>2×2</code> RLHF tone-vs.-spine decoupling (~30 KB).</sub>
    </td>
    <td align="center" width="50%">
      <a href="volumes/06_lucky_guesses_and_spinoffs.md">
        <img src="covers/06_Cover_Lucky_Guesses_And_Spinoffs.jpg" alt="Lab Volume 6: Lucky Guesses and Spin-Offs" width="320" /><br />
        <b>Lab Vol. 6: Lucky Guesses &amp; Spin-Offs</b>
      </a><br />
      <sub>Side-by-side breakdown of 22 real-world AI, silicon, security, and physics convergences vs. the <i>Programming Pallas Cat</i> studio take, plus 8 dev-hardware bonus tropes (~17 KB).</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <a href="volumes/07_the_review_bus_chronicles.md">
        <img src="covers/07_Cover_The_Review_Bus_Chronicles.jpg" alt="Lab Volume 7 Special Bonus: The Review-Bus Chronicles" width="320" /><br />
        <b>Special Bonus • Lab Vol. 7: The Review-Bus Chronicles</b>
      </a><br />
      <sub>Behind-the-scenes "Director's Commentary" on the 5-monitor desk (<code>MG-C</code>, <code>DAG-N</code>, <code>DAG-O</code>, <code>DAG-C</code>, <code>PIP</code>), 6 Bus Rules, and real dispatches <code>[#001]–[#037]</code> behind <code>constellation-eval</code> (~12 KB).</sub>
    </td>
  </tr>
</table>

---

## Companion Ecosystem

* **Empirical Benchmarks & Runtime Guardrails:** [TheGalaxy404/constellation-eval](https://github.com/TheGalaxy404/constellation-eval) (`MIT`)
* **Generalized 6-Skill Markdown Pack & Templates:** [TheGalaxy404/centaur-skills](https://github.com/TheGalaxy404/centaur-skills) (`MIT`)
* **Published Comic Series (`Skill Origins` & `Season 1`):** [TheGalaxy404/programming-pallas-cat](https://github.com/TheGalaxy404/programming-pallas-cat) (`CC-BY-4.0`)

## License

All conceptual essays, diagrams, and Pallas Cat teaser covers in this repository are licensed under **Creative Commons Attribution 4.0 International (`CC-BY-4.0`)** (`LICENSE`).
