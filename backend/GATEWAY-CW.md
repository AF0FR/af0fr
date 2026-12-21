# Gateway CW operations

The public page lives at /gatewaycw. Start the API with its normal PostgreSQL configuration. Startup creates the membership and published log tables. The public log is separate from the legacy live-session endpoints.

## Telegraph Road Special Event · 2027

Weekend operations are scheduled for July 24–25 on 80m, 40m and 20m CW, with 15m and 10m optional if conditions allow. The 40m anniversary net is Tuesday, July 27 at 7 PM Central (July 28 at 00:00 UTC). Weekend hours, frequencies and the event call sign remain open.

## Before launch

- Set GCW_SITE_URL to the public page including /gatewaycw. Use the existing SMTP settings and set GCW_FOUNDER_EMAIL before AF0FR registers. Verify delivery to an operator-controlled mailbox and test certificate recovery.
- Set GCW_LOG_KEY to a long random secret in the backend environment. Leave it empty to keep the log read-only. Share it only with net control, use HTTPS, and rotate it when operators change. Never put it in the Angular environment.
- Confirm the opening date, clear operating frequencies, and planned event call before announcing them. The countdown shows recurring Central time slots even before launch.
- For a separate domain, update GCW_SITE_URL and backend allowed origins, configure the frontend API URL and make the AF0FR return links absolute. Serve Angular routes through the application entry point. Keep a backup of PostgreSQL when migrating.

## After each session

Open Station log → Net control desk. Record the start in UTC, using the next calendar day for Tuesday evening Central. Include one consenting station per line with an optional two-letter state. Every field in a published record is public. Never include private contact information. For a historical dispatch, enter the text as sent using letters, digits and spaces, and include context and a source URL.

Publish once per start time and band. Verify the entry and playback in the public log. Corrections require a database administrator to review the gcw_log record identified by started and band. For special events, select Special event and use the event call as control. Visitors can look up their call in the station log and print the matching session certificate.

The map connects approximate town centers. Verify archival evidence before adding station locations. Credit contributors and record permission to reproduce any material before publication.
