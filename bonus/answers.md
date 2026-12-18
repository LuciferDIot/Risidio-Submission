# Bonus: Unreal Metadata Tooling (Part 1 Answers)

### 1. Experience
I have built Python scripts to clean data and make JSON and HTML reports. I also built a full Unreal Engine game for my research, published here: https://scholar.google.com/citations?user=Nm9vev8AAAAJ. I have not used Perforce (P4) on a team yet, only Git.

### 2. Why Read-Only Matters
A scanner must stay read-only so anyone can run it safely without breaking the project. If it could edit or delete files, it might remove an asset still used by a Blueprint or level, or clash with files another teammate is editing.

### 3. Role-Based Views
I would keep one raw scan and add a simple filter list for each team, so everyone sees only their own files (like `Meshes`, `Textures`, `Materials`, and `Animations` for the art team, or `Cameras` for the camera team). Then I would group those files by area or type and add up their sizes. To handle scattered folders, I would group by Unreal name prefixes (`SK_`, `SM_`, `T_`, `M_`) and `referencers` links instead of folder names alone. To handle missing or unused assets, I would flag empty or indirect unused `referencers` and missing `referencers` targets for someone to check instead of deleting anything.
