# Instagram auto-posting · one-time setup

About 15 minutes, once. After this the publisher posts the day's 4 items at 12:15, 16:15, 19:15 and 22:15 India time. Meta changes its menu names now and then, so follow the closest match if a label differs.

## 1. Make the account a Creator account (free)

Instagram app → profile → ☰ → **Settings and activity** → **Account type and tools** → **Switch to professional account** → **Creator**. Pick a category such as *Comedian* or *Artist*. You can keep it from showing on the profile.

## 2. Create the Meta app

1. Go to https://developers.facebook.com → log in with Facebook → **My Apps** → **Create app**.
2. Use case: **Manage messaging & content on Instagram** (the "Instagram API" use case). Name it something like *Zoo Publisher*. Finish creating it.
3. In the app dashboard open **Instagram** → **API setup with Instagram login**.
4. Under **Generate access tokens**, click **Add account** and log in as `the.unfiltered.zoo`. If it asks you to add the account as an **Instagram Tester**, do so under **App roles → Roles**. Then accept the invite in the Instagram app: Settings → **Website permissions** → **Apps and websites** → **Tester invites**.
5. Make sure the permissions include `instagram_business_basic` and `instagram_business_content_publish`.

The app can stay in development mode. It only needs to post to your own account.

## 3. Copy the two values

Back in **API setup with Instagram login**, next to your account:

- the **Instagram user ID** (a long number)
- **Generate token** → copy the access token. Treat it like a password: don't paste it in chat, in GitHub, or anywhere else.

The token lasts 60 days. The publisher renews it automatically when Meta allows. If it ever warns that the token is 50+ days old, repeat this step and step 4.

## 4. Give them to the cloud job

1. Open https://claude.ai/code and open the environment settings for **Default** (the environment the scheduled tasks use).
2. Under **Environment variables**, add:
   ```
   IG_USER_ID=<the number>
   IG_ACCESS_TOKEN=<the token>
   ```
3. Under **Network access**, choose **Custom** and allow at least `graph.instagram.com` and `anshbajpai05.github.io`, keeping the default package and GitHub access. Or choose **Full**.

## 5. Let the cloud job write to the media host

The public media files live in https://github.com/AnshBajpai05/unfiltered-zoo-media, served at https://anshbajpai05.github.io/unfiltered-zoo-media/. On https://github.com/apps/claude → **Configure**, add **unfiltered-zoo-media** to the repositories the Claude app can access, as you did for The-Unfiltered-Zoo.

## That's it

From the next slot onward, posts go out by themselves.

**Controls** (edit `automation/feedback.md` on GitHub, branch `organized-studio`; the phone app works):

| Write this line | Effect |
| --- | --- |
| `AUTO-POST: OFF` | Nothing publishes until you delete the line |
| `HOLD: Z076` | Skips that item. Separate several IDs or dates with commas, e.g. `HOLD: 2026-12-20, R-20261213-03` |

Every post is recorded in `automation/days/<date>/publish_plan.json` with its Instagram link. Posts carry Instagram's **AI info** label, because the artwork is AI-assisted. To turn the label off, set `"is_ai_generated": false` in `automation/instagram.json`.
