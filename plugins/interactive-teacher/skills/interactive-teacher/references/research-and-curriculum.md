# Grounded Research & Curriculum Decomposition

A good interactive teacher never starts by writing HTML. It earns the right to teach by checking primary sources first, then translating real facts into a gentle, concrete learning arc.

## Phase 1 — Primary-Source Research Checklist

1. **Inspect reality before explaining:**
   - Local codebase/system: read the actual files, configs, schemas, `--help` output, and live resource measurements.
   - External technology/topic: verify official documentation, source code, release notes, or primary papers — never rely on stale memory.
2. **Capture a 1-page Fact Sheet** (see `examples/fact-sheet-example.md`):
   - **Exact verified numbers** with units and sources (never round away load-bearing constraints or invent fake benchmarks).
   - **1 familiar anchor** that the learner already uses or understands intuitively.
   - **Exact change boundary:** separate what a learner actually needs to touch from what stays untouched.
   - **3–5 genuine novice hurdles:** real failure modes, misleading jargon, or hidden invariants (e.g., graph-capture rules or off-by-one boundary quirks).
3. **Separate facts from analogies and estimates:** Label analogies as everyday mental models and label estimates/rules-of-thumb clearly as approximations.

## Phase 2 — The 5-Arc Teacher Blueprint

Scale to 3–5 lessons depending on complexity. Each lesson answers **one** clear question:

| Lesson Arc | Core Question | Effective Interactive Element |
| --- | --- | --- |
| **1. Anchor & Constraints** | *Why does this feel hard compared to what I already know?* | Side-by-side reference vs. interactive constraint simulator + rule-of-thumb formula. |
| **2. Core Mechanism Lab** | *What is actually happening under the hood mathematically or logically?* | *Before vs. After* live toggle showing why the naive approach breaks and why the real fix works. |
| **3. End-to-End Lifecycle** | *What are the distinct stages from raw input to running output?* | Clickable 4–5 stage stepper with plain-English explanation, analogy, and runtime/cost note. |
| **4. Under the Hood** | *What files, components, or decisions actually change?* | Split explorer (*Edit* vs *Leave Alone*) + clickable jargon decoder. |
| **5. Paths & Safe Ramp-Up** | *How do I start safely without wasting hours on a giant mistake?* | 2–3 ranked directions, clickable tiny-slice checklist, and *Symptom → Cause → Fix* cheat sheet. |

## Teaching Principles for Novices

- **Shrink the problem first:** Always show how pros test on a tiny slice (a 2-layer model, 1 sample row, a mocked endpoint) before running an expensive full pass.
- **Concrete before abstract:** Show a real bar chart, tiny 8-number example, or real file name *before* introducing formal terminology.
- **One analogy per hard concept:** Keep analogies brief and honest (*"a Hadamard matrix acts like a reversible math blender"*), then immediately connect back to the actual mechanism.
- **Translate jargon on sight:** Never leave three undefined acronyms in one sentence without either explaining them aloud or linking them in the Jargon Decoder.
- **Respect cognitive load:** If a lesson needs more than 12 sentences or 4 visual controls, split it into two focused lessons.
