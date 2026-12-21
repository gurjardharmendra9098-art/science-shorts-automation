import os, pickle, mimetypes
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/drive.file"
]

def get_services():
    token = os.environ["GOOGLE_TOKEN_JSON"]
    info = __import__("json").loads(token)
    creds = Credentials.from_authorized_user_info(info, SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    youtube = build("youtube","v3",credentials=creds)
    drive = build("drive","v3",credentials=creds)
    return youtube, drive

def main():
    video = Path("output/science-short.mp4")
    if not video.exists():
        raise FileNotFoundError(video)
    youtube, drive = get_services()

    title = Path("output/title.txt").read_text(encoding="utf-8").strip()
    description = (
        "आज का रोचक Science Fact हिंदी में!\\n"
        "ऐसे ही विज्ञान के वीडियो के लिए चैनल को Subscribe करें।\\n"
        "#Science #HindiFacts #Shorts"
    )
    media = MediaFileUpload(str(video), mimetype="video/mp4", resumable=True)
    # Set public only after the Google API project is eligible for public uploads.
    # New/unverified API projects may be restricted to private uploads by YouTube.
    privacy = os.getenv("YOUTUBE_PRIVACY_STATUS","private")
    body = {
        "snippet":{"title":title[:100],"description":description,
                   "tags":["science","hindi facts","education","shorts"],
                   "categoryId":"27"},
        "status":{"privacyStatus":privacy,"selfDeclaredMadeForKids":False}
    }
    response = youtube.videos().insert(
        part="snippet,status", body=body, media_body=media
    ).execute()
    print("YouTube video ID:",response.get("id"))

    folder_id = os.getenv("DRIVE_FOLDER_ID","").strip()
    if folder_id:
        drive_file = {
            "name": video.name,
            "parents":[folder_id],
            "mimeType":"video/mp4"
        }
        uploaded = drive.files().create(
            body=drive_file,
            media_body=MediaFileUpload(str(video),mimetype="video/mp4",resumable=True),
            fields="id,name"
        ).execute()
        print("Drive backup:",uploaded.get("name"),uploaded.get("id"))
    else:
        print("DRIVE_FOLDER_ID not set; Drive backup skipped.")

if __name__ == "__main__":
    main()
