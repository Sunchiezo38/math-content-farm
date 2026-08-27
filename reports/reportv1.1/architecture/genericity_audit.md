# Genericity audit

- `app/pipeline/build.py` imports no concrete recipe and contains no concept slug branch.
- `app/storyboard/compiler.py` contains only supported vocabulary and entity resolution.
- `app/hooks/generator.py` obtains all topic language from `ConceptCard.hook_material`.
- Both concepts ran `hooklab` and `build` through identical generic CLI forms.
- Recipe lookup is confined to `recipe_id -> recipe` registration.
