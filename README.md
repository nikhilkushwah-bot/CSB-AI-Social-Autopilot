# CSB AI Social Autopilot

A phone-friendly, low-cost starter project for creating and coordinating original vertical videos for two separate channels:

- **Instagram Creator:** [@crazy_star_boy001](https://www.instagram.com/crazy_star_boy001/)
- **YouTube:** [@starx_zone](https://youtube.com/@starx_zone)

One content pipeline, separate channel identities and metadata.

## What this repository contains

- Claude Skill instructions for research, scripting, production briefs, editing QA, and publishing checks.
- Channel configuration (public profile links only; no credentials).
- Reusable prompts and a structured content record.
- An n8n workflow starter JSON with a scheduled trigger and safe placeholder nodes.
- A local validation script for content records.

## Important: what is and is not automated yet

**This is a prepared project scaffold, not a live connected bot.** Creating a GitHub repository or uploading this ZIP does not start background automation.

True unattended publishing requires external services and account authorization:
1. An always-on workflow runner (n8n Cloud or a self-hosted server).
2. An AI model API or another accessible model integration.
3. A video/image generation provider with an API and available quota.
4. A rendering service/server (for example FFmpeg).
5. Media storage accessible to the publishing APIs.
6. Meta app + eligible Instagram Professional account + required publishing permissions.
7. YouTube Data API + OAuth authorization for the correct channel.

A genuinely unlimited, always-on, fully automatic video factory cannot be promised at ₹0. Free tiers have quotas, and some required services may require payment. This project is designed to start at zero cost where possible, with manual approval/testing until every integration is verified.

## Install the Claude Skill

Upload the folder `claude/skills/csb-social-autopilot/` as a custom Skill in Claude if custom Skills are available on your plan/UI. Alternatively, in Claude Code, place the folder in:

`~/.claude/skills/csb-social-autopilot/`

Then ask Claude:

> Use CSB AI Social Autopilot to prepare my first original 7-day content plan for Instagram @crazy_star_boy001 and YouTube @starx_zone. Do not claim publishing is connected.

## Import the n8n starter

1. Open your n8n workspace.
2. Choose **Workflows → Import from File**.
3. Select `n8n/CSB-Social-Autopilot-Starter.json`.
4. Review the workflow. It intentionally contains placeholder steps; connect real providers before activation.
5. Do not enable unattended publishing until test uploads and permissions are verified.

## Upload this project to GitHub from Android

1. Download and extract the ZIP on your phone.
2. Open your repository `CSB-AI-Social-Autopilot`.
3. Tap **Add file → Upload files**.
4. Select the extracted project files and folders (not just the ZIP).
5. Commit the upload.

If GitHub mobile/browser upload does not allow selecting folders, upload files in batches or use GitHub's web interface in desktop mode.

## Security

- Never commit passwords, API keys, OAuth tokens, cookies, or recovery codes.
- Store secrets in n8n's encrypted Credentials store.
- Do not put secrets in prompts, README files, screenshots, or public repository commits.
- Keep publishing disabled while testing.
- Use original scripts and visuals; use only audio you own or are licensed to use.
