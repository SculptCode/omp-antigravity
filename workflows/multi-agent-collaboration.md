# Workflow: Multi-Agent Collaboration

**Trigger:** Tasks requiring coordinated handoffs across Researcher, Architect, Planner, Developer, Reviewer, and Debugger.

## Stages
1. **Research + Architecture (Parallel):** `omp-researcher` maps existing code while `omp-architect` evaluates design constraints.
2. **Planning:** `omp-planner` consumes both outputs and produces the execution graph.
3. **Implementation Fan-Out (Parallel):** Multiple `omp-developer` agents execute disjoint tracks (`Workspace: "share"` or `"branch"` if overlapping).
4. **Quality Gate:** `omp-reviewer` audits the integrated result; any failures route to `omp-debugger`.

## Verification Criteria
- Each subagent receives explicit file ownership and done criteria.
- Integration conflicts are resolved and verified by tests.
