# PULSE personal-account connection

The personal account runs as a **separate worker** from the token bot:

- Token bot: `python main.py`
- Personal account: `python -m app.account.runner`

Both use the same group settings database. The account worker currently listens
for incoming group messages and accepts only owner-authored commands. It does
not automatically delete messages, mute/ban members, change admins, or execute
other destructive moderation actions.

## Runtime configuration

Set these in the private environment of a host with persistent private storage:

- `SPLUS_BOT_TOKEN`, `OWNER_ID`, and `DATABASE_URL` as for the token bot.
- `ACCOUNT_SESSION_DIR`: absolute path on a persistent private volume.
- `ACCOUNT_SESSION_NAME`: session basename; default `pulse_personal`.

The session directory is excluded from Git and should be readable only by the
worker account. Do not put session files in the repository, public artifacts,
logs, backups shared with other users, or chat messages.

## Login boundary

This integration intentionally does not request a phone number, OTP, or
2-factor password from chat and does not create a session automatically.
The separate login/provisioning step must be performed by the account owner in
a trusted private environment. Once an authorized session exists at
`ACCOUNT_SESSION_DIR/ACCOUNT_SESSION_NAME.session`, the worker can start with
`python -m app.account.runner`.

## Verification status

SplusLib is a third-party, community-maintained library, not an official
Soroush Plus SDK. Its README documents `SplusClient`, `on_message`,
`start()`, `get_me()`, and `run_until_disconnected()`. This adapter is
therefore an integration candidate, not a claim of production verification.
Test first with a non-sensitive test account and test group. Verify message
delivery, chat IDs, owner identity, reconnect behaviour, host persistence, and
account revocation before relying on it.

The current worker forwards owner-authored commands to the existing settings
service only. Real moderation actions must remain disabled until each API
operation and its permissions have been independently verified.
