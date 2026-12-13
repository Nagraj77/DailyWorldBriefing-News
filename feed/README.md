# Published feeds

- `latest.json`: Daily Newspaper edition, generated once per day on the existing 08:00 IST schedule.
- `weekly.json`: Weekly review, generated on Sunday at 09:00 IST.
- `realtime.json`: Separate rolling Realtime Notifications stream, refreshed by its own best-effort five-minute GitHub Actions schedule and retaining up to 72 hours of collected stories.

The realtime feed does not replace or modify the Daily Newspaper edition. The realtime collector does not call the OpenAI API; it retains source-index headlines, publisher/source names, publication dates, RSS/search previews and links. Feed records are not full newspaper article text.
