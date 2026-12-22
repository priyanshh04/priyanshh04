# Blue-black profile setup

The files are ready for the main branch of [priyanshh04/priyanshh04](https://github.com/priyanshh04/priyanshh04). The package contains no tokens. The repository must be public for the README to appear on your profile.

## Windows and VS Code

1. Extract the archive. In VS Code open a PowerShell terminal in a folder where you keep repositories. If you already have the profile repo, open it and use `git pull --ff-only` instead of cloning again.
2. For a fresh copy run

   ```powershell
   git clone https://github.com/priyanshh04/priyanshh04.git
   Set-Location priyanshh04
   ```

3. Copy README.md, SETUP.md, assets, scripts and .github into the repository root. Replace the previous README. Keep the existing .git folder. If you installed the older After Hours package, remove only its obsolete .github/workflows/activity.yml and .github/activity.py to prevent two writers updating the same graphic. Stage those deletions separately if applicable.
4. Review and publish

   ```powershell
   git add README.md SETUP.md assets scripts .github/workflows/profile.yml
   git diff --cached --stat
   git commit -m "Refresh profile and generate GitHub activity dashboard"
   git push origin main
   ```

5. Check [Refresh profile](https://github.com/priyanshh04/priyanshh04/actions/workflows/profile.yml). The initial push starts it. To request a fresh run, use Actions → Refresh profile → Run workflow → main. After a bot update run `git pull --ff-only` before your next edit.

## Metrics

The starter card records the default branch commit results returned by GitHub for the five featured repositories on 22 December 2026, including all authors. Its calendar covers only the last 364 days. The first successful run replaces it with the account card.

- All-time commits sum GitHub's totalCommitContributions by calendar year. This is a profile contribution count, which follows GitHub's attribution rules. Local commits, unmerged branches and inaccessible private activity may be absent.
- Public repo and star totals use owned, non-fork public repositories. Followers come from the public profile.
- The heatmap groups 364 UTC dates into 52 columns of seven days ending today. Color intensity scales to the busiest day. Contributions include more than commits. Current streak allows today to be unfinished. Both streaks are limited to this window.
- Language percentages use bytes reported for up to 25 languages per owned public non-fork repository, excluding the profile repository. They measure code volume, not proficiency.

## Refresh and troubleshooting

The workflow checks every 15 minutes at minutes 07, 22, 37 and 52 UTC. GitHub can delay scheduled jobs or pause them after inactivity. The displayed timestamp is the last saved snapshot. The graphic updates on changed metrics or a new UTC day. Failed requests leave the previous image in place.

Only the built-in GITHUB_TOKEN is used. The workflow needs permission to write contents on main. If a push is denied, inspect the Actions log and repository policies. Respect branch protections. No personal token is needed for the public metrics. If main requires a pull request, generate the card locally and submit the change through your usual review process.

For local testing use Python 3.10+ and run `python scripts/test_profile.py`. To refresh locally, install GitHub CLI, authenticate with `gh auth login` and run `python scripts/profile.py`. Review any locally generated metrics before publishing because a personal login may have access to private contributions. No pip dependencies are required.

GitHub controls the page background. The local SVGs use a fixed dark palette. The role line rotates every four seconds and supports reduced motion.
