# Daily World Briefing v3.4.0 — Zero Cost Edition

Android Java/WebView + PC PWA. Start with `SETUP_AUTOMATED_NEWS.md`. The separate public news package contains only backend, feed, web and the news workflow; Android source can remain private.

No OpenAI key is required for scheduled editions. The free editions are rule-based RSS metadata digests, not AI-generated or full-article summaries. The legacy AI helper remains in the source for compatibility, but scheduled generation never invokes it.

Daily, weekly and realtime feeds remain separate. Original source metadata and the app's learning, dictionary, audio, saved stories, offline and reading habits features are retained. Generated learning practice is simpler than in the previous paid design.

Android background notifications use WorkManager (realtime 15-minute minimum, editions 30-minute target, subject to OS delay). PC notifications require the PWA open. Firebase push is not implemented in this release. See `BUILD_APK.md` for compilation instructions; no APK is included.

Historical changelogs describe older versions, not current setup.
