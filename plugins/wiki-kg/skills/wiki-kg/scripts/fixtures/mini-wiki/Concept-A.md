---
type: concept
up: "[[Home]]"
tags: [fixture, concept]
extends: "[[Concept-B]]"
supports: "[[Concept-B]]"
related: "[[Source-X]], [[Concept-B]]"
---

# Concept A

A fixture concept page. It declares one frontmatter `extends` edge to
Concept-B, one `supports` edge to Concept-B, and two `related` edges, to
Source-X and Concept-B. The two targets are written as one string, the
form that YAML authors often use in place of a list; the extractor must
emit an edge for each.

Body mentions of [Concept B](Concept-B) ([*partOf*](Edge-Types#partOf))
and [Source X](Source-X) emerge as `mentions` edges from the extractor.
The Concept-B mention uses Variant 1 inline annotation so the extractor
also emits a `partOf` typed edge alongside the `mentions` edge.
