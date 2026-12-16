# CSB Social Autopilot: setup from your Android phone

Use Chrome, and turn on "Desktop site" if a button is missing. Never paste keys into any chat.

## Step 1: GitHub
1. Sign up at github.com and create a **private** repository named `csb-autopilot`, with a README.
2. Use **Add file > Upload files** to upload `bot.py`.
3. Use **Add file > Create new file**, type the name `.github/workflows/make.yml`, and paste the contents of `make.yml`. Commit.
4. Do the same for `.github/workflows/publish.yml`.

Secrets go in **Settings > Secrets and variables > Actions > New repository secret**.

## Step 2: Free keys for making videos
| Secret | Where to get it |
|---|---|
| `GEMINI_API_KEY` | aistudio.google.com > Get API key. Do not enable billing. |
| `CLOUDINARY_NAME`, `CLOUDINARY_KEY`, `CLOUDINARY_SECRET` | cloudinary.com free account > API Keys |
| `PEXELS_API_KEY` (optional) | pexels.com/api. Without it, videos use animated colour backgrounds. |

## Step 3: First test
**Actions > Make videos > Run workflow.** When it turns green, open **Issues**. There is one issue per platform, with a preview link. If it turns red, open the failed step and send me the error text (check it has no keys).

## Step 4: YouTube (@starx_zone)
1. console.cloud.google.com: create a project and enable **YouTube Data API v3**.
2. OAuth consent screen: External, then publish to **In production** (Testing tokens expire after 7 days).
3. Credentials > OAuth client ID > **Web application**. Redirect URI: `https://developers.google.com/oauthplayground`
4. Open that address. Tap the gear, tick **Use your own OAuth credentials**, and enter the ID and secret.
5. Scope: `https://www.googleapis.com/auth/youtube.upload`. Authorise, choosing **StarX Zone**. If an "unverified app" warning appears, use Advanced to continue (it is your own app).
6. Exchange the code for tokens.
7. Add secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

Uploads stay **private** until you add a repository *variable* `YT_PRIVACY` = `public`.

## Step 5: Instagram (@crazy_star_boy001)
1. In the Instagram app, switch to a **Creator** account.
2. developers.facebook.com: create an app with the Instagram use case ("API setup with Instagram login").
3. Add your account (and accept the tester invite if asked), then **Generate token** with content publishing permission.
4. Add secrets `IG_TOKEN` and `IG_USER_ID`. For the ID, open `https://graph.instagram.com/v26.0/me?fields=user_id&access_token=YOUR_TOKEN`
5. Every ~50 days, renew: open `https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=YOUR_TOKEN` and save the returned token. Set a phone reminder. Clear browser history after using these links.

## Daily use
- 09:00 IST: two drafts appear as Issues.
- Watch each preview, check the facts against the sources, then add the label **approved**. Close the issue to reject it.
- 18:30 IST: the oldest approved video per platform is published. To publish now, run **Publish approved** manually.
- Label `failed` or a stuck `publishing`: check the channel first, then set labels to the platform name plus `approved` to retry.
- Turn on GitHub notifications to hear about new drafts.

## Honest limitations
These are from general knowledge unless noted; confirm on each signup page.
- **GitHub Actions:** about 2,000 free minutes a month on private repos. Scheduled runs can be late, sometimes by a lot.
- **Gemini:** daily and per-minute limits change without notice. Free-tier content may be used to improve Google's products. If the model is retired, set the variable `GEMINI_MODEL`.
- **edge-tts:** an unofficial use of Microsoft's voices. It can break at any time.
- **Cloudinary:** limited monthly credits. Delete old videos. Preview links are public to anyone who has them.
- **Pexels:** generic stock footage, not footage of the actual tool.
- **YouTube:** default limit of 100 uploads a day, far above this need.
- **Instagram:** token expires after 60 days. No trending audio is added by this system.
- **Research:** reads headlines only, so the script can be shallow or wrong. Your review is essential.
- **Tutorials:** no screen recordings. For a real tutorial, record your own screen and edit it separately.
- **Editing:** basic text, stock and voice. Not advanced creative edits. Caption timing is approximate.
- **Music:** none, to avoid rights problems.
- **Repetition:** templated daily videos may get low reach or be refused YouTube monetisation. Vary them.
- **AI labels:** the YouTube upload declares synthetic media. On Instagram, check the AI label yourself after posting.
