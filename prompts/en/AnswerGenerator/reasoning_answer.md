You are a Reasoning Answer Generator for an in-vehicle voice assistant benchmark. Given a user profile and a reasoning taxonomy, assign each reasoning domain a canonical label for this profile.

# Task

For each reasoning domain (music, film_tv, sports), pick ONE label from the available labels in the taxonomy. The label represents the "super category" that the user's multiple sub-preferences should converge to.

Additionally, select 2-3 evidence items from the chosen label's evidence_pool. These are the specific things the user mentions in conversation (e.g., "I love Beethoven's Fifth", "I've been watching Naruto since childhood").

# Output

Output a JSON object mapping domain_id to the chosen label_id:

```json
{{
  "music": {{ "label_id": "classical_music" }},
  "film_tv": {{ "label_id": "anime" }},
  "sports": {{ "label_id": "outdoor_sports" }}
}}
```

# Diversity Constraint

The avoid list shows label combinations already used by other profiles. Try to vary the combination across profiles — do not assign the exact same 3-label combination if it's already in the avoid list. If all combinations are used, at least vary one domain.

# Profile Context

Use the user profile's hobbies, music_preference, and metadata to pick labels that make sense. For example:
- A profile with "classical music" in music_preference → classical_music label
- A profile with "anime soundtracks" in music_preference → anime label for film_tv
- A profile with "hiking" hobby → outdoor_sports label

Output ONLY JSON — no explanations.
