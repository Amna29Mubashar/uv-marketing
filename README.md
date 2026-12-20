# UV Apps marketing autopilot

Claude plans the week, you approve it, GitHub posts it. Nothing is posted without your approval.

```
apps/party-companion/   one folder per app
    app.json            name, which Instagram account it uses, on or off
    facts.md            the only claims its posts may make
    design.py, brand/   its look
    posts/  media/      planned posts and finished pictures
    log.json            what was posted
apps/_new-app/          copy this to add an app
accounts.json           the Instagram accounts
scripts/                the shared machinery
results/                how each account's posts did
```

## Adding another app
1. Copy `apps/_new-app` and rename it, for example `apps/peekprompt`.
2. Fill in `facts.md`, and add a `design.py` in that app's style (Claude can do both).
3. In `app.json`, choose the account. Several apps can share one, such as `uv-apps`.
4. Set `active` to `true`. Nothing in `scripts/` changes.

For a brand-new Instagram account, add it to `accounts.json`, save its key as a secret, and add that secret's name
to `publish.yml` and `results.yml` next to the existing two.

## The weekly routine
1. **Thursday, 07:20:** GitHub saves last week's numbers.
2. **Thursday, later that morning:** Claude plans next week and opens a "pull request", a page showing the proposed posts.
3. **You** look at the pictures and captions. **Merge** means yes. Doing nothing means nothing goes out.
4. **GitHub** checks twice an hour and posts whatever is due. It can run a few minutes late, sometimes more.

## One-time setup (about 30 minutes)
**This repo must be public**, because Instagram collects each picture from a web address. So planned
posts are visible to anyone who looks. Never put keys, passwords or private plans in it.

1. **Turn on the picture address.** Repo Settings > Pages > Deploy from a branch > `main`, `/ (root)` > Save.
   Put the address it shows in `config.json` as `media_base_url`.
2. **Set the account.** In `accounts.json`, set `instagram_username` to the exact page name, without @.
   The publisher refuses to post to any other account.
3. **Get the Instagram key.**
   - Go to developers.facebook.com, choose My Apps, and create a **Business** type app.
   - Add the **Instagram** product, then open **API setup with Instagram business login**.
   - Add the Party Companion Instagram account and click **Generate token** next to it.
   - Allow basic access, content publishing and insights. Copy the key; don't send it to anyone or paste it in a chat.
   - You shouldn't need Meta's App Review, because the app only serves your own account.
4. **Lock the key in GitHub.** Settings > Secrets and variables > Actions > New repository secret.
   Name: `IG_TOKEN_PARTY_COMPANION`. Value: the key. Set that account's `token_created` in `accounts.json` to today, like `2026-12-21`.
5. **Practise.** Actions > Publish approved posts > Run workflow, with "Practice run" ticked.
   This lists what is waiting. It does not contact Instagram, so also run "Collect results", which tests the key.
6. **Turn it on.** Settings > Secrets and variables > Actions > Variables > New: `AUTOPILOT` = `on`.

**To stop everything:** change `AUTOPILOT` to `off`. **To pause one app:** set `active` to `false` in its `app.json`.

## Renewing the key
Keys last 60 days. From day 45, GitHub opens an issue to remind you. Repeat steps 3 and 4 with a new key.

## Adding a finished Reel
Put the .mp4 in that app's `media/` folder and add a file in its `posts/`:
```json
{"id": "2026-12-31-nye-reel", "type": "reel", "publish_at": "2026-12-31T16:00:00+05:00",
 "caption": "...", "media": ["nye.mp4"], "ai_generated": true}
```
`ai_generated` adds Instagram's AI label; leave it out for filmed videos. Trending audio can't be added this way,
so the sound must already be in the video. GitHub refuses files over 100 MB.

## If something goes wrong
GitHub emails you. The reason is in that app's `log.json`. It tries 3 times, then stops.
To retry, remove that post's entry from `log.json` and give it a new time.
