# Spec files and handoffs

## The file

1. Update an existing spec before creating one. Put it where the project keeps design documents. If `.agent-runtime/` has an active run, update its contract instead of competing with it.
2. Keep only sections that carry a decision: the contract, current state with sources, open decisions, design choices, slices, and planned verification.
3. Record the choices an implementer cannot make alone: names, interfaces, data shapes, exact values. Not function bodies.
4. If the request holds several independent capabilities, split it into one spec each and state the dependency order.
5. A spec longer than the change it describes is writing the code. Cut it.

   Wrong: empty "Risks", "Timeline", and "Stakeholders" sections
   Correct: the contract, one open decision, two slices

## Handoff

Give the other agent, per slice: criteria, preserved behavior, source files, decisions, blockers, and proof. Name the test file, layer, and focused command so it does not decide them again. Do not ask for the same test at two layers.

## Afterwards

Make the spec describe what was built, or mark it done. A later change to shipped behavior gets a short note of what changes, not a rewrite.
