# Kiruthiga’s midnight coding room

The banner pairs a cream or plum notebook header with a single pixel-art scene. Lavender frames the room, sage picks out plants and code, and dusty pink ties the coffee cup, fairy lights, and sleeping cat together. Every illustration is a self-contained SVG. Section headings, project descriptions, and the toolbox use native Markdown so the portfolio remains readable at narrow widths.

GitHub’s picture element switches the hero with the reader’s color scheme. The fairy lights and steam move only when the browser reports no reduced-motion preference. The role strip uses a short stepped cursor animation and keeps its text visible throughout. All artwork has a useful static state.

## Profile audit

The public profile showed eight repositories, a native contributions calendar, and a Popular repositories panel. The display name was Kiruthiga B. No bio, location, website, public contact link, or custom pins were visible. The same-name profile repository returned 404 and was absent from the account’s repository listing, so there was no profile README or workflow history to preserve.

The education line comes from Kiruthiga’s supplied biography. Project descriptions and toolbox entries come from public project documentation. Credential and training claims were left out pending public verification.

## Suggested GitHub bio

AI & Data Science student · Building explainable ML and thoughtful software with Python, Java & React.

## Suggested pins

1. [ReTryp](https://github.com/Kiruthiga0315/ReTryp) — strongest full-stack example with a documented recovery pipeline and clear approval step.
2. [JudicialFlow](https://github.com/Kiruthiga0315/Judicial_Flow) — demonstrates scheduling constraints, audit trails, and simulation design.
3. [Nirnay Credit](https://github.com/Kiruthiga0315/Nirnay-Credit) — demonstrates explainable modeling and synthetic-data evaluation in a team project.
4. [CarbonKavach](https://github.com/Kiruthiga0315/CarbonKavach) — reserve candidate. Its public description and TypeScript were verified, but the root README was unavailable. Review documentation and runnable setup before pinning.

Four suitable candidates surfaced. Start with the first three and fill more slots when there are documented projects cleared for public showcase.

## Activity

The README links directly to GitHub’s native calendar. The local crescent artwork is self-contained. No statistics endpoint is required. Platane’s SVG-only action documents custom contribution colors and theme variants. A snake could be enabled after publication and an initial successful run. This release uses the live native calendar and does not embed a generated snake.

## Publish through a pull request

On GitHub create a **public** repository named **Kiruthiga0315** under **Kiruthiga0315**. Initialize it with a README so the default branch exists. From an authenticated Git terminal, use the following commands with this deliverable’s full path in place of /path/to/Kiruthiga0315.

```bash
git clone https://github.com/Kiruthiga0315/Kiruthiga0315.git profile-repo
cd profile-repo
git status --short
git switch -c design/cozy-github-profile
cp -R /path/to/Kiruthiga0315/. .
git add README.md assets docs
git diff --cached --check
git commit -m "Build illustrated GitHub profile"
git push -u origin design/cozy-github-profile
```

Open a pull request from the feature branch into the repository’s default branch. Preview its README in GitHub under both themes before merging. Then open the profile and verify that the illustrations load, the cards resize, and the calendar link scrolls into view. Use **Edit profile** for the bio and **Customize your pins** for the native repository list.
