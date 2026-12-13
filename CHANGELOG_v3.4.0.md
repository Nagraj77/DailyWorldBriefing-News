# v3.4.0 — Zero Cost Edition
- Scheduled daily/weekly generation uses deterministic source metadata and no OpenAI API; legacy optional helper not called.
- One public-only scheduled workflow with independent daily, weekly and realtime files and catch-up checks; manual APK builds only.
- Separate public deployment package excludes Android source.
- Daily/weekly Android polling target reduced from six hours to 30 minutes; missing weekly feed no longer prevents daily sync.
- UI labels and cache version updated; expired realtime stories no longer resurrected.
- 18 offline backend tests passed; JavaScript syntax checks passed. Android build, live RSS, Pages and phone delivery unverified. FCM is not implemented.
