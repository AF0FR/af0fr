# Gateway CW operations

The public page lives at /gatewaycw. Start the API with its normal PostgreSQL configuration. Startup creates the membership and current activity tables. The public log is separate from the legacy live-session endpoints.

## Telegraph Road Special Event · 2027

Weekend operations are scheduled for July 24–25 on 80m, 40m and 20m CW, with 15m and 10m optional if conditions allow. The 40m anniversary net is Tuesday, July 27 at 7 PM Central (July 28 at 00:00 UTC). Weekend hours, frequencies and the event call sign remain open.

## Before launch

- Set GCW_SITE_URL to the public page including /gatewaycw. Use the existing SMTP settings and set GCW_FOUNDER_EMAIL before AF0FR registers. Verify delivery to an operator-controlled mailbox and test certificate recovery.
- Confirm the opening date, clear operating frequencies, and planned event call before announcing them.
- For a separate domain, update GCW_SITE_URL and backend allowed origins, configure the frontend API URL and make the AF0FR return links absolute. Serve Angular routes through the application entry point. Keep a backup of PostgreSQL when migrating.

## On the air

Use NetLogger for all contact logging. Gateway CW has no automatic NetLogger connection. Anyone can select Start net under On the air, enter a frequency in MHz and optionally add a historical message of up to 300 characters. Choose Go live to publish. Each visitor can reveal the blurred message. The message is public, so omit personal information.

Anyone can choose End net to clear the card. It also goes offline automatically after two hours. Other browsers refresh within about 30 seconds.

The map connects approximate town centers. Verify archival evidence before adding station locations. Credit contributors and record permission to reproduce any material before publication.
