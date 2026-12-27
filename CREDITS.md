# Credits

Other public skill collections were studied before these were built, in December 2026. No text or code was copied from them. These are the ones that shaped the work, and how.

| Project | Licence | The idea it gave |
|---|---|---|
| [pragyapanda/client-ops](https://github.com/pragyapanda/client-ops) | MIT | Linking a ticket to the line of the meeting it came from |
| [lechithinh/ba-claude-skills](https://github.com/lechithinh/ba-claude-skills) | MIT | Checking requirements for vague words |
| [medhakara/spec-to-delivery](https://github.com/medhakara/spec-to-delivery) | MIT | Letting a script check traceability |
| [BrickyStudios/ai-fact-checker-claude-skill](https://github.com/BrickyStudios/ai-fact-checker-claude-skill) | MIT | Letting a script confirm quotes and sums |
| [ArsenOria/oria-raid-log-skills](https://github.com/ArsenOria/oria-raid-log-skills) | MIT | Auditing a RAID log for gaps |
| [product-on-purpose/pm-skills](https://github.com/product-on-purpose/pm-skills) | Apache 2.0 | Publishing test cases beside the skills |
| [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | MIT | Showing what product managers already have, so it could be left out here |
| [45ck/business-analysis-skills](https://github.com/45ck/business-analysis-skills) | MIT | The same for business analysts |

Methods that belong to other people:

- **The three things one agent shouldn't have together** (private data, text from outside, a way to send things out) come from Simon Willison, who calls them [the lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/).
- **The ranges in the metric check** use the Wilson score method for one share and Newcombe's 1998 method for the gap between two. The tests compare the results with Newcombe's published examples.
- **The structure of the skills** follows [Anthropic's guide to writing skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).

The HR figures in the metric check examples come from the IBM HR sample data set, which is fictional. My [HR attrition repository](https://github.com/Manali-Aranke/hr-attrition-dashboard) has its licence and source.
