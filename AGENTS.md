# Client Projects Workspace (`~/Work/02_Clients`)

- Strict Confidentiality: keep each client inside its own subfolder (`02_Clients/<ClientName>/<Project>/`).
- Never send proprietary client code, footage, or credentials to free zero-retention-exception models.
- Never read or commit client `.env*` secrets or raw media binaries (`Proxy/`, `01_Raw/`).
- Prune temporary `Proxy/` and render caches (`~/.agents/scripts/media_prep.sh prune <project>`) once client approves final deliverables.
