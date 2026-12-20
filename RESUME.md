# RESUME — read this fully before doing anything

You are Claude Code starting a NEW session on a PC that was reset (Windows reinstalled after a 0xc000014c boot error, 2026-12). The previous session's memory, settings and CLAUDE.md user files were lost from C:. Everything below is the context you need. Do not assume anything not written here: verify against git, the code, and the old transcripts.

## Owner and working style
- Owner: Abuzaid (Windows user `abuza`, PC `desktop-tbn8ch7`, Dell G3 3500, Windows 11, Node 22 via nvm, Git, GitHub CLI, VS Code, Python 3.12, VS Build Tools C++, Android Studio on D:).
- GitHub: logged in as `abuzaidpc`; orgs `The-Binary-Brain-Network` (slate, Folio, pass, tbn-website, freshfolds-website, *-releases) and `The-Big-Brand-Network` (client websites). Git identity in .gitconfig: teamsgoggle.
- ASK BEFORE DELETING anything. Never delete files, branches, DB rows or Supabase data without an explicit yes naming the exact items.
- Never paste or print secrets (.env, signing keys, licence private keys, tokens, BitLocker keys). Never touch BitLocker state. Never commit .env or *.secret.txt files.
- Keep C: lean. Data and projects live on D:. npm cache is D:\Dev\npm-cache, Gradle D:\Dev\gradle, Android SDK D:\Android\Sdk.
- Commit and push work often: the reset taught us that anything only on this disk is at risk. Push every branch you create.

## Where things are
- This project's working copy is under `D:\Temp - Download\TBBN\The Binary Brain Network\<Project>` (the real one, with the full git history and unpushed work already pushed on 2026-12-20). The copies cloned in `D:\Dev\` are fresh clones and are STALE for slate, Folio and pass: do not work in them.
- Old Claude Code transcripts and file history from before the reset are readable at `D:\UsersBackup_Abuzaid\.claude\projects\<folder-name>\` (and `file-history`). Search them (read-only) to recover decisions, TODOs and context. Never read or copy `.credentials.json`.
- Old profile backup: `D:\UsersBackup_Abuzaid`. Dell archive: `E:\SupportAssist_Backups` (not unpacked).
- Backups: an incremental D: to E: backup script is planned in `D:\Tools\Backup`. Keep project docs on D:.

## Supabase (project `tbn-admin`, id lnzkhmtyxykkmxwiewvg)
Tables: products, clients, licenses, audit_log, trial_devices (RLS on). Test data still in production and awaiting the owner's approval to delete: clients "Hotel Sunrise" and "Endpoint Check Hotel" with their licences and trial devices, plus "TBBN Test Harness DELETE ME" rows. Do not delete without approval.

## First steps in this session
1. `git status`, `git branch -a`, `git log --oneline -15`, and read README/docs/CLAUDE.md in the repo.
2. Search the old transcripts folder for this project (last few sessions) and summarise: what was being built, what was finished, what was left.
3. Write a short PENDING.md in the repo root listing open items and verify each against the code. Show it to the owner before big changes.
4. Then continue with the pending list below, asking about anything unclear.

## PROJECT: TBN Website (The Binary Brain Network marketing site)
Path: D:\Temp - Download\TBBN\The Binary Brain Network\tbn-website   Repo: The-Binary-Brain-Network/tbn-website (public), main, fully pushed.
Sister projects: Folio, Pass and Slate are TBN products; the site presents them. Check that download links point at the *-releases repos.
Pending: verify from the old transcript folder `D--Temp---Download-TBBN-The-Binary-Brain-Network-tbn-website`; confirm hosting (Vercel?) and the domain are still connected; ask the owner for anything unclear.
