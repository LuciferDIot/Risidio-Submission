# Bonus: Unreal Metadata Tooling (Part 1 Answers)

### 1. Experience
The candidate has experience building Python data processing and reporting pipelines (cleaning structured datasets, extracting metadata, and generating JSON and HTML outputs), while not yet having direct production experience with Unreal Engine or Perforce (P4).

### 2. Why Read-Only Matters
A reporting tool needs to stay read-only so artists and technical directors can run checks safely without risking broken asset references, accidental file checkouts, or lost work. If a scanner could edit or delete assets directly:
- Removing an asset that looks unreferenced could break level blueprints, sequences, or dynamically loaded assets that the scanner missed.
- Automatic edits or moves could clash with locked files in Perforce, corrupt binary `.uasset` dependencies, or break team members' local workspaces.

### 3. Designing a Role-Based View (Costume and Art Team)
To turn a flat inventory into a costume and art view:
- **Filter by asset role and path:** Keep art-relevant categories (`Meshes`, `Textures`, `Materials`, `Animations`) and follow dependency links (`referencers`) rather than relying only on folder names.
- **Group sensibly:** Group by character or prop area (such as `Costume`, `Materials`, `Props`), then by asset category, with size totals in KB or MB so heavy textures and meshes stand out.
- **Handle scattered or missing assets:** Match assets across folders using naming prefixes (`SK_`, `SM_`, `T_`, `M_`) and dependency paths, and flag empty `referencers` as potentially unused or broken links for human review instead of deleting anything.
