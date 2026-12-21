# Daily Hindi Science Shorts (mobile setup)

This starter creates a simple vertical science-facts video with Hindi TTS and uploads it using YouTube Data API. It is a basic slideshow-style video, not premium AI-generated footage. The five built-in facts rotate in order; this is not live trend research.

## Schedule
The workflow uses GitHub's timezone-aware schedule: `0 8 * * *` with `timezone: Asia/Kolkata`. Scheduled runs can still be delayed by GitHub.

## Important YouTube API restriction
YouTube may restrict uploads from unverified API projects to private visibility. The workflow defaults to `private` for the first test. After verifying the video and Drive backup, set repository variable `YOUTUBE_PRIVACY_STATUS` to `public` to enable public publishing. Check current YouTube API policies and quota before enabling automatic public publishing.

## Required GitHub secrets
- `GOOGLE_TOKEN_JSON`: OAuth user token JSON with refresh_token and scopes:
  - https://www.googleapis.com/auth/youtube.upload
  - https://www.googleapis.com/auth/drive.file
- `DRIVE_FOLDER_ID`: ID of the Drive folder used for backups.

Do not paste tokens/passwords into chat or commit them to the repository.

## Mobile setup
1. Create a GitHub repository.
2. Upload all files from this ZIP, including `.github/workflows/daily.yml`.
3. In Google Cloud Console create a project and enable YouTube Data API v3 and Google Drive API.
4. Configure OAuth consent and create an OAuth client suitable for the authorization method you use. Add both scopes above and authorize your own Google account. Obtain a refreshable OAuth token JSON securely.
5. In GitHub repository: Settings > Secrets and variables > Actions:
   - New repository secret `GOOGLE_TOKEN_JSON` = complete token JSON.
   - New repository secret `DRIVE_FOLDER_ID` = Drive folder ID.
   - Under Variables, add `YOUTUBE_PRIVACY_STATUS` = `private` initially.
6. Actions tab > Daily Hindi Science Short > Run workflow to test.
7. Check Actions logs, YouTube Studio and Drive folder.
8. Only after successful testing and confirmation that your API project can publish publicly, change the variable to `public`.

## Notes
- This starter uses gTTS, which requires internet access and is not an offline TTS engine.
- It makes a static science-themed background with Hindi voice; it does not yet generate scene-specific AI images or captions.
- A scheduled workflow is not guaranteed to start at the exact minute.
- Never commit OAuth credentials, client secrets or refresh tokens.
