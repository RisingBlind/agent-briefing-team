# Build Notes — how this was built

This system was designed and built by Son Kim by directing AI: I set the
design, wrote the specifications each agent works to, judged the outputs,
and required revisions until the behaviour matched the specification. I do
not hand-write the code; my work is the direction — the same method I use
in my professional practice and teach to others.

## The method, as applied here

**The expected result was defined first.** Before any prompt was written,
the acceptance test for this system was stated plainly: given a topic, the
pipeline must produce a brief in which every factual claim traces to the
research notes, gaps are stated as gaps, and nothing is invented to fill
space. Every design choice below serves that test.

**Each agent is a written specification.** The four prompts in `prompts/`
were written the way I write any working brief: role, inputs, task, rules,
an exact output contract, and — the part most prompt writers skip — what
the agent must do when its input is insufficient. Failure behaviour is
specified, not hoped for.

**The critic gate exists because self-grading fails.** In early design
sketches, the writer checked its own draft; the checks were lenient in
exactly the places the draft was weakest. Splitting the jobs — the Critic
finds, the Editor fixes, neither does the other's work — made the
critique honest. The sample run in `sample-output/` shows the gate
working: the Writer's draft contains two statistics the notes never
supported, the Critic names both with the required fix, and the Editor's
final brief carries neither.

**Prompts were iterated against outputs, not taste.** Each prompt went
through drafts. The changes that mattered were structural: giving the
Researcher a `[NEEDS SOURCE]` marker so uncertainty is visible downstream
instead of buried; requiring the Critic to quote the exact claim at fault
so the Editor never has to guess; forbidding the Editor from adding new
material, which closed the last route by which invented content could
reach the final brief.

**The stubs are honest.** The dry-run responses in `stubs/` are samples
written for the bundled topic, labelled as stubs in the files themselves.
They demonstrate the pipeline's behaviour; they are not presented as live
model output, and neither is the sample run.
