---
name: obsidian
description: Read, search, and create notes in the Obsidian vault.
---

# Obsidian Vault

**Location:** Set via `OBSIDIAN_VAULT_PATH` environment variable (e.g. in `~/.hermes/.env`).

If unset, defaults to `~/Documents/Obsidian Vault`.

Note: Vault paths may contain spaces - always quote them.

## Hermes/WebUI path handling

When the user gives a Windows vault path such as `F:\ObsidianFiles\Work\...`, first map it to the mounted vault used by Hermes/WebUI:

- Preferred current mount: `/vault/...`
- WSL fallback: `/mnt/f/ObsidianFiles/Work/...`

Check both the literal path and the Markdown file form. For example, `.../week-01/mon` may actually be `/vault/2026/week-01/mon.md` rather than a folder.

Use `read_file`, `search_files`, `write_file`, and `patch` for note operations when available; reserve shell commands for cases these tools cannot cover.

## Read a note

```bash
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"
cat "$VAULT/Note Name.md"
```

## List notes

```bash
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"

# All notes
find "$VAULT" -name "*.md" -type f

# In a specific folder
ls "$VAULT/Subfolder/"
```

## Search

```bash
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"

# By filename
find "$VAULT" -name "*.md" -iname "*keyword*"

# By content
grep -rli "keyword" "$VAULT" --include="*.md"
```

## Create a note

```bash
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"
cat > "$VAULT/New Note.md" << 'ENDNOTE'
# Title

Content here.
ENDNOTE
```

## Append to a note

```bash
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"
echo "
New content here." >> "$VAULT/Existing Note.md"
```

## Wikilinks

Obsidian links notes with `[[Note Name]]` syntax. When creating notes, use these to link related content.

## Safe folder/file refactors

When renaming or nesting Obsidian folders/files, preserve links explicitly:

1. List the affected tree with `search_files(target='files')` and read the likely hub notes before moving anything.
2. Search the vault for old paths/names with `search_files(..., file_glob='*.md')`, including both Markdown links (`[x](./old/path.md)`) and wikilinks (`[[vault/old/path.md]]`).
3. Move files/folders with a small Python script when spaces or multiple operations are involved; refuse to overwrite if both source and target exist.
4. Update relative Markdown links based on the new file location, URL-encoding spaces in Markdown link targets when useful (for example `./daily%20schedule/mon.md`).
5. Update vault-relative wikilinks to the new vault path (for example `[[2026/week 01/daily schedule/english-log.md]]`).
6. Validate after the move by parsing all affected Markdown files and confirming each internal Markdown link and wikilink resolves to an existing file. Also verify old source paths no longer exist.
7. Report only the final structure and link-check result unless the user asks for detailed logs.
