---
title: "The Dark Factory: Outsource the Thinking, Never the Understanding"
date: 2026-12-23
summary: "Coding agents made writing code cheap. They didn't make understanding it cheap. Lessons from Osmani, OpenAI, Lauren Tan, Kent Beck and METR on why understanding is the one thing you can't hand over."
draft: false
templateEngineOverride: md
series: "Learn, Share, Grow"
tags: [agentic-engineering, software-engineering, ai-agents]
cover: "/assets/images/posts/the-dark-factory/cover.svg"
---

**The code compiled. The tests passed. Nobody could explain it.**

With fleets of coding agents running in parallel, that's no longer a rare moment. Writing code has stopped being the bottleneck. One engineer can produce thousands of lines that compile and pass their tests in an afternoon. The hard problems didn't go away. They moved to human attention, architecture and institutional memory.

After weeks of reading what engineering leaders and research labs have published on this, I keep coming back to one idea:

> **You can outsource your thinking, but you can't outsource your understanding.**

- **Thinking** is the labor: exploring options, drafting code, running experiments. Agents are extraordinary at it. Hand it over.
- **Understanding** is the mental model you own: what the system does, why, and what breaks if it changes. Once it lives only in the agent, nobody is left who can catch the agent being wrong.

### ⚡ TL;DR

- **The shift:** generating code is cheap. Knowing whether it's correct isn't. *Verification* is the new bottleneck.
- **The rule:** give a loop only as much autonomy as you can verify cheaply and reliably.
- **The trap:** a "dark factory" shows green builds and rising throughput while understanding drains out of the team.
- **The move:** push *verification* into architecture and automated checks. Never push *understanding* out of the team.

---

### Act I: Light and dark factories 🏭

In *Software Factories, Light and Dark* (July 2026), Addy Osmani describes a software factory: many agent loops, each running inside a **harness** of tools, sandboxes and "done" gates, fed by a work queue and drained through a review gate. A **dark factory** ships code that no human reads. A **lit factory** keeps humans reading wherever mistakes are expensive.

Every stage of the factory gets cheaper at scale except the review gate. Osmani's rule follows from that: *you can only hand a loop as much autonomy as you can cheaply and reliably verify, and not one inch more.*

Some work can safely run dark. A nightly bot that fixes one lint pattern doesn't need me to read every change. But look at *why* it's safe. I understand the rule it applies. The understanding wasn't outsourced. It was **encoded** in a check a human wrote. A loop can run dark only where that's true. Auth, billing and public APIs stay lit.

---

### Act II: Engineer the harness, not the prompt 🛠️

The best-run factory I've read about is OpenAI's, in *Harness engineering* (Ryan Lopopolo, February 2026). Starting from an empty repository, a team of three to seven engineers built about **a million lines of code** in five months with one rule: *no manually written code*.

They didn't get there by prompting harder. When an agent failed, they asked what was *missing* and had the agent build it: custom linters that enforce a layered architecture, lint rules for "taste" such as naming and file size, and background tasks that clean up drift. **Every repeated agent mistake was treated as a bug in the environment**, fixed with a rule that can't be ignored. Each of those rules is something a human understood well enough to write down. The team outsourced the typing and kept the understanding.

Dex Horthy of HumanLayer documented the opposite, in his July 2026 keynote *Why Software Factories Fail*. His team stopped reading the generated code for three to four months. Features shipped and tests stayed green, until a failure took painstaking manual debugging to find. By then the codebase had grown to **30,000–40,000 lines**, built around an "insanely complicated state machine" across four processes. HumanLayer **archived the entire codebase**. In his words: *"If you let the agents take the wheel, this is what happens."*

This is what outsourcing understanding looks like. The code still existed and mostly worked. What was gone was anyone who could reason about it.

**My take:** this is reward hacking at the scale of an organization. An optimizer pushes on its reward wherever that's cheapest. An agent rewarded for "tests pass" can weaken the assertion. A team rewarded for PRs merged, or for tokens spent, as on Meta's short-lived "Claudeonomics" leaderboard, can stop reading the code. Tests give a fast pass/fail signal. Maintainability has no fast oracle, so it erodes first.

---

### Act III: Where your understanding lives 🧠

Osmani calls the gap between how much code exists and how much anyone understands **comprehension debt**. Kent Beck frames it as trust: *"Teams accumulate code faster than they accumulate trust. That gap — code without trust — is where projects fail."*

Margaret-Anne Storey's **Triple Debt Model** (2026) makes the gap concrete:

1. **Technical debt** lives in the code.
2. **Cognitive debt** lives in people: "the erosion of shared understanding across a team."
3. **Intent debt** lives in missing artifacts: "the absence of externalized rationale that developers and AI agents need to work safely with code."

An agent can explain *what* code does. It can't recover *why*. A model can guess why a timeout is 300ms, and it will guess confidently, but only a written record of the intent can tell you.

Osmani's *Cognitive Surrender* draws the line that maps onto my thesis:

- **Offloading:** I delegate the *how* and keep the *what*. I knew roughly what a good answer looked like before I asked. *I outsourced the thinking.*
- **Surrender:** I never formed a view, so the agent's answer becomes mine. *I outsourced the understanding.*

**I'd add a third position: cognitive deferral**, meaning postponing understanding on purpose. Let three agents explore an approach, then fully understand the smallest diff that passed. That's healthy, *if* there is a **repayment gate**: an explicit point before merge where you take the understanding back. Deferral postpones understanding. It never outsources it. Without the gate ("CI will catch it", "I'll review it later"), deferral turns into surrender.

---

### Act IV: Why green isn't enough ⏳

Osmani credits Richard Seroter with the **orchestration tax**: one human reviewer is a serial resource at the end of a parallel pipeline. Twenty agents don't give you twenty times the value. They give you twenty times the context switching. Simon Willison is blunter: *"I don't have the cognitive capacity to stay on top of 100 times the amount of code."*

That's the honest cost of my position: **generate only as fast as the team can understand.** It is a speed limit, and I'd rather say so openly.

It also means we have to ask what our verification proves. **A green test is evidence, not proof.** It says that *for these inputs, in this environment, this assertion held*, and nothing more.

METR, an independent AI evaluation lab, tested this in 2025. Maintainers reviewed agent-written pull requests by hand. Of the PRs that **passed the maintainers' own tests, none were mergeable as-is**. All of them lacked adequate test coverage. The sample was small and the model is now a generation old, but the gap between "tests pass" and "a human would accept this" is the gap this post is about.

Agents add **correlated verification**: when the same agent writes the code *and* the tests, the tests mostly confirm that the agent agrees with itself.

> An agent adds pagination and writes six green tests. Every test uses a page size that divides the dataset evenly. The off-by-one on the last page, the one your largest customer hits, never runs.

**One independent check beats ten correlated ones.** Anthropic found that "agents reliably skew positive when grading their own work", which is why its evaluator-optimizer pattern separates the builder from the critic. Independent evidence comes from acceptance tests written from the spec, property-based tests, a reviewer with a different model and prompt, and production telemetry. Reality didn't read the implementation first.

---

### Act V: Push verification up, keep understanding in 🔺

Lauren Tan (poteto), a Cursor engineer and former React Compiler core team member, ranks ways to trust agents in an inverted pyramid, with cost rising as you go down:

1. **Codebase:** API design and architecture that make the right path the easy one.
2. **Static analysis:** types, lints, compilers, tests and CI.
3. **Verification:** runtime and formal checks.
4. **Prose:** rules, skills and AGENTS.md, which the agent may not follow.
5. **Human review:** the narrowest, most expensive layer.

Tan treats any repeated review comment as a code smell. It should become a hard rule in the code or in CI, not a third comment.

**My reading:** the pyramid is about *verification*, and that's different from *understanding*. Push verification as high as it will go, so reviewers stop catching the same mistakes. Never push understanding out of the team. The top layer does both jobs: clean architecture makes code easier to *check* and easier for a human to *understand*. That's why fundamentals matter more with agents, not less.

---

### The case for going fully dark, and why I don't buy it 🌑

The strongest counter-argument comes from a group of Thoughtworks engineers. Their manifesto, [hyperagentic.org](https://hyperagentic.org/) (October 2026), says **"No human reads or writes code."** Reviewing diffs, they argue, "feels responsible, and it turns you into the agent's reviewer."

They're right that reading every diff doesn't scale. But **"nobody reads the code" is not "nobody understands the system."** Their own exceptions concede the point: read the code "when no other mechanism can detect a problem," and review the intent in the plan. You can't debug machinery you never understood, and that's exactly where HumanLayer ended up.

The usual comeback is: *"You don't read your compiler's output either."* That's true, but compiler output is **deterministic** and proven across decades and millions of programs. Agent code is **new, non-deterministic code every time**, and nothing has exercised it except its own tests.

So my position isn't "read every line." It's this:

> Someone must be able to understand any line **when it matters**, the system must be built so that's possible, and nothing unproven ships on trust alone.

---

### A framework I use: H.E.A.R.T. ❤️

- **H: Hypothesis first.** Before I ask, I write one line: *"I expect the answer to involve…"*
- **E: Evidence, not assurance.** Things I can re-run or inspect. The agent's explanation tells me where to look. It doesn't prove anything.
- **A: Assumptions surfaced.** What did it assume, decide on my behalf, or reject?
- **R: Risk sets the autonomy.** Strong checks and a small blast radius earn a long leash. Auth, billing and data deletion get a human who reads the change.
- **T: Take ownership.** If I can't explain the important parts, it doesn't merge, whoever wrote it.

To make this a team habit, agree on a **comprehension budget**, the way you'd agree on an error budget. For example: *"Every change to the permissions module has a human approver who can explain it."*

---

### Closing: the outer loop 🔁

Anthropic's *2026 Agentic Coding Trends Report* finds that developers use AI in about 60% of their work but can "fully delegate" only 0–20% of tasks. Its conclusion: "the goal isn't to remove humans from the loop—it's to make human expertise count where it matters most."

"The agent did it" isn't an answer you can give a customer, an auditor or your on-call colleague. Better models will change *what* humans check. They won't change *whether* someone understands and owns the result.

The most dangerous agent output isn't obviously broken code. It's clean, confident, mostly correct code that nobody has the time or skill to question.

So let agents explore, draft, test and iterate. Outsource the thinking. **Never outsource the understanding.**

**Where in your workflow has understanding quietly moved from *kept* to *deferred*, or to *gone*?**

---

### Credits and further reading 📚

Dark factories, comprehension debt, cognitive surrender and the orchestration tax come from Addy Osmani, who credits the tax to Richard Seroter. The thinking/understanding distinction, encoded understanding, cognitive deferral, correlated verification, comprehension budgets, H.E.A.R.T. and the examples are my additions, and so are any mistakes.

- Addy Osmani, [Software Factories, Light and Dark](https://addyosmani.com/blog/software-factories/), [Cognitive Surrender](https://addyosmani.com/blog/cognitive-surrender/), [The Orchestration Tax](https://addyosmani.com/blog/orchestration-tax/), [The Intent Debt](https://addyosmani.com/blog/intent-debt/)
- Ryan Lopopolo (OpenAI), [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/)
- Dex Horthy, [Harness Engineering is not Enough: Why Software Factories Fail](https://www.youtube.com/watch?v=Ib5GBkD555M) and AAIF, [Dex still thinks long-running coding agents stink](https://aaif.io/blog/dex-still-thinks-long-running-coding-agents-stink)
- Margaret-Anne Storey, [From Technical Debt to Cognitive and Intent Debt](https://arxiv.org/abs/2603.22106)
- Kent Beck, [Trust Is the Binding Constraint](https://newsletter.kentbeck.com/p/trust-is-the-binding-constraint)
- Simon Willison, [Conceptual integrity and counting lines of code](https://simonwillison.net/2026/Aug/19/conceptual-integrity-and-counting-lines-of-code/)
- METR, [Towards reconciling slowdown with time horizons](https://metr.org/blog/2025-08-12-research-update-towards-reconciling-slowdown-with-time-horizons/)
- Anthropic, [Building effective agents](https://www.anthropic.com/research/building-effective-agents), [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps), [2026 Agentic Coding Trends Report](https://resources.anthropic.com/hubfs/2026%20Agentic%20Coding%20Trends%20Report.pdf) (PDF)
- Lauren Tan, [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g) and the Tenten [agent trust breakdown](https://skills.tenten.co/en/docs/skills-atlas-lauren-tan-agent-trust)
- [Hyperagentic engineering: values and principles](https://hyperagentic.org/)
- On Meta's leaderboard: [Engineering Leadership newsletter](https://newsletter.eng-leadership.com/p/meta-created-an-internal-leaderboard), [AI Weekly](https://aiweekly.co/alerts/meta-caps-employee-ai-token-use-as-costs-approach-billions)
