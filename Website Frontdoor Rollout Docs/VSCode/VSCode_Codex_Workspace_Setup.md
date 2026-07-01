# VS Code + Codex Workspace Setup for 8westit-website

## Repository

GitHub repository:
https://github.com/Seckcey/8westit-website.git

## Recommended laptop software

Install these before development:

1. Visual Studio Code
2. Git for Windows
3. Node.js LTS
4. pnpm
5. GitHub CLI
6. Microsoft OneDrive desktop sync
7. Microsoft 365 Apps: Word, Excel, OneNote, Teams, Planner
8. Windows Terminal
9. PowerShell 7
10. Optional but useful: Figma Desktop or Adobe Illustrator for vector polishing

## OneDrive project folder

Recommended path:

```text
OneDrive - 8 West Ventures LLC\Projects\8WestIT\8westit-website
```

Do not put `node_modules` into a manually synced archive folder. OneDrive can sync the project folder, but keep large generated caches out of the repo using `.gitignore`.

## Clone repo

```powershell
gh auth login
cd "$env:OneDrive\Projects\8WestIT"
git clone https://github.com/Seckcey/8westit-website.git
cd 8westit-website
```

If the repo is empty and you extracted the starter project first:

```powershell
git init
git remote add origin https://github.com/Seckcey/8westit-website.git
git branch -M main
git add .
git commit -m "Initial 8 West IT front door scaffold"
git push -u origin main
```

## VS Code workspace setup

Open the folder:

```powershell
code .
```

Create `.vscode/extensions.json`:

```json
{
  "recommendations": [
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss",
    "github.vscode-github-actions",
    "github.copilot",
    "ms-vscode.powershell"
  ]
}
```

Create `.vscode/settings.json`:

```json
{
  "editor.formatOnSave": true,
  "files.eol": "\n",
  "terminal.integrated.defaultProfile.windows": "PowerShell",
  "typescript.tsdk": "node_modules/typescript/lib"
}
```

## Codex workflow rules

Give Codex small, phase-limited tasks. Use the roadmap boundaries:

- Website can add marketing, docs, onboarding, release notes, public content, and portal links.
- Website must not implement Milepost product features such as device dashboards, monitoring, patching, ticketing, remote tools, automation, or AI remediation.
- Every task must run `pnpm lint` and `pnpm build` before commit.
- Commit at the end of each completed task.

## First commands after extracting starter site

```powershell
pnpm install
pnpm lint
pnpm build
git status
git add .
git commit -m "Add front door rollout scaffold"
git push
```

## Branching model

Use simple branches:

```powershell
git checkout -b phase-1-foundation
```

Merge only after build passes.
