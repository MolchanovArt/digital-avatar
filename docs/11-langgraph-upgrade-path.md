# LangGraph Upgrade Path

## Recommendation

Do not start this project with LangGraph unless the plain-Python runtime becomes clearly insufficient.

## Good reasons to add it later

- durable checkpointing
- interrupts and approvals
- long-running resumable workflows
- branching control flow

## Bad reason to add it

Because the starter looks more sophisticated on paper.

The default path should remain simple until real runtime pressure justifies the extra machinery.
