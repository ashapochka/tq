# calendar-connection Specification

## Purpose

Connecting tq to the user's Google Calendar, and disconnecting it: the user gives the
Desktop OAuth client they downloaded once, signs in through the browser (or pastes the
address the browser shows), and tq creates a calendar named "tq" that only it may change,
keeping the sign-in in an owner-only file in its data folder. Disconnecting ends the sign-in
at Google and deletes that file. Every refusal changes nothing and says what to do next.
Sending the tasks to the calendar is a later capability.

## Requirements

### Requirement: Connect signs in through the browser or the pasted address
The system SHALL, on `tq calendar connect`, print a sign-in link, wait up to the sign-in time limit (5 minutes, the setting `calendar_sign_in_seconds`) for the sign-in to arrive at tq's listener on `127.0.0.1` or as a pasted address, whichever comes first (the listener when both are ready), create an empty calendar named `tq`, and send no task.

#### Scenario: A first connect with a client file creates the calendar
- **GIVEN** no Google Calendar credentials file exists, the file `desktop-client.json` is a Google client file for a desktop application, and the fake Google accepts the sign-in code
- **WHEN** the user runs `tq calendar connect --client-file <path to desktop-client.json>` and the browser's redirect `/?code=<code>&scope=https://www.googleapis.com/auth/calendar.app.created&state=<state>&authuser=0` arrives with the right `state`
- **THEN** standard output is the three lines of the sign-in message, then `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`, then `You can delete the downloaded client file; tq keeps what it needs.`
- **AND** the browser's page says `Signed in to tq. You can close this tab and return to the terminal.`
- **AND** the fake Google's record shows one calendar creation with the name `tq` and the description `Filled by tq from your tasks. Edits made here are overwritten, and deleting this calendar removes the tasks from Google.`, and no event written
- **AND** the credentials file holds the client ID, the client secret, a refresh token and the calendar ID
- **AND** the command exits with status 0

#### Scenario: A pasted address completes the sign-in
- **GIVEN** a stored client, no refresh token, and the fake Google accepts the sign-in code
- **WHEN** the user runs `tq calendar connect` and pastes the address `http://127.0.0.1:<port>/?state=<state>&code=<code>&scope=https://www.googleapis.com/auth/calendar.app.created` with the right `state`
- **THEN** standard output ends with the line `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`
- **AND** the command exits with status 0

#### Scenario: The browser's sign-in wins over a line pasted at the same moment
- **GIVEN** a stored client, and the browser's redirect with the right `state` and a pasted address with a different `code` are both ready when the wait begins
- **WHEN** the user runs `tq calendar connect`
- **THEN** the fake Google's record shows the code of the browser's redirect and not the pasted one
- **AND** the command exits with status 0

### Requirement: The wait skips what is not this sign-in's and stops cleanly
The system SHALL ask again for an unusable pasted line, one that is not an address with a `state` and either a `code` or an `error`. It SHALL end the connect as a refusal for a pasted address whose `state` is not this sign-in's, and ignore the same request at the listener. At the sign-in time limit it SHALL refuse the connect. When the user interrupts the wait, it SHALL save nothing and close the listener.

#### Scenario: A pasted line that is not the sign-in address is asked for again
- **GIVEN** a stored client
- **WHEN** the user runs `tq calendar connect`, pastes the line `hello`, and then pastes the address with the right `state` and a `code`
- **THEN** standard error holds the line `That is not the address tq is waiting for; paste the whole address from the browser's address bar: ` once
- **AND** the command exits with status 0

#### Scenario: The listener ignores a request from another sign-in and keeps waiting
- **GIVEN** a stored client, and a request to the listener with a `state` that is not this sign-in's arrives before the right one
- **WHEN** the user runs `tq calendar connect`
- **THEN** the other request is answered with status 400 and the text `This is not the sign-in tq is waiting for.`, and the answer does not contain its `code`
- **AND** the wait goes on, the right redirect then completes the sign-in, and the command exits with status 0
- **AND** the fake Google's record shows no use of the other request's `code`

#### Scenario: Connect gives up when no sign-in arrives in time
- **GIVEN** a stored client, no credentials file with a refresh token, and no redirect and no pasted line arrive within the sign-in time limit
- **WHEN** the user runs `tq calendar connect`
- **THEN** the last line of standard error is `tq: No sign-in arrived within 5 minutes, so tq is not connected. Run tq calendar connect again.`
- **AND** the command exits with status 1
- **AND** the listener's port is closed

#### Scenario: An interrupted connect saves nothing
- **GIVEN** the credentials file holds a client and no refresh token, and no redirect and no pasted line have arrived
- **WHEN** the user runs `tq calendar connect` and presses Ctrl-C during the wait
- **THEN** standard error is the waiting prompt followed by one line end
- **AND** the command exits with status 130
- **AND** the credentials file is as it was
- **AND** the listener's port no longer accepts a connection

### Requirement: Connect says what will leave the machine before the sign-in link
The system SHALL print on standard output, before the link, `tq will later send the titles and due times of your open tasks to a Google calendar named "tq"; edits made there will be overwritten.`, then `Open this link in your browser and sign in:`, then the link alone on its line, and SHALL print the waiting prompt `Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, paste the address from its address bar here: ` on standard error.

#### Scenario: Connect names what it will send before it prints the link
- **GIVEN** a stored client
- **WHEN** the user runs `tq calendar connect`
- **THEN** the first three lines of standard output are the sentence above, `Open this link in your browser and sign in:` and a link that starts with `https://accounts.google.com/o/oauth2/v2/auth?`
- **AND** the link carries the scope `https://www.googleapis.com/auth/calendar.app.created`, a `code_challenge_method` of `S256`, and a `redirect_uri` of `http://127.0.0.1:<port>`
- **AND** standard error holds the line `Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, paste the address from its address bar here: `

### Requirement: Connect takes the client from the downloaded client file
The system SHALL require `--client-file <path>` on the first connect, copy only the client ID and secret from that file, read at most the read limit (64 KiB, 65536 bytes, the setting `calendar_max_read_bytes`) of it, and never print the file's path or a value from it.

#### Scenario: A first connect without a client file is refused
- **GIVEN** no Google Calendar credentials file exists
- **WHEN** the user runs `tq calendar connect`
- **THEN** standard error is `tq: tq has no Google client yet. Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.`
- **AND** the command exits with status 1
- **AND** no credentials file exists and the fake Google's record is empty

### Requirement: A client file that cannot be used is refused
The system SHALL refuse a client file that is a symbolic link, is not a regular file, does not exist or cannot be read, is not JSON or is larger than the read limit, has no `installed` object, holds a `web` or `service_account` entry, or has a client ID or secret not shaped like Google's. It SHALL never take Google's addresses from the file.

#### Scenario: A client file for a web application is refused
- **GIVEN** the file `desktop-client.json` holds a `web` entry in place of `installed`
- **WHEN** the user runs `tq calendar connect --client-file <path>`
- **THEN** standard error is `tq: The client file is for a web application; create a client of type Desktop app in the Google Cloud console.`
- **AND** the command exits with status 1 and no credentials file exists

#### Scenario: A client file holding a service account key is refused
- **GIVEN** the file `desktop-client.json` holds a service account key
- **WHEN** the user runs `tq calendar connect --client-file <path>`
- **THEN** standard error is `tq: The client file holds a service account key, not an OAuth client; create a client of type Desktop app in the Google Cloud console.`
- **AND** the command exits with status 1 and no credentials file exists

#### Scenario: A file that is not a Google client file is refused
- **GIVEN** the file `desktop-client.json` is, in turn, text that is not JSON, a JSON file of 65537 bytes (one byte over the read limit), a JSON object with no `installed` entry, and a JSON file whose client ID and secret are not shaped like Google's
- **WHEN** the user runs `tq calendar connect --client-file <path>` once with each
- **THEN** for the first three, standard error is `tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console.`
- **AND** for the fourth, standard error is `tq: The client file's client ID or secret does not look like Google's; download the client's JSON again.`
- **AND** each exits with status 1 and no credentials file exists

#### Scenario: A client file that does not exist is refused
- **GIVEN** the path `missing-client.json` names no file
- **WHEN** the user runs `tq calendar connect --client-file <path>`
- **THEN** standard error is `tq: The client file cannot be read: No such file or directory.`
- **AND** the command exits with status 1, no credentials file exists, and the path appears in no output

#### Scenario: A folder given as the client file is refused
- **GIVEN** the path names a folder
- **WHEN** the user runs `tq calendar connect --client-file <path>`
- **THEN** standard error is `tq: The client file is not a regular file; give the downloaded file itself.`
- **AND** the command exits with status 1 and no credentials file exists

#### Scenario: A client file given as a symbolic link is refused
- **GIVEN** `desktop-client-link.json` is a symbolic link to a valid client file
- **WHEN** the user runs `tq calendar connect --client-file <path of the link>`
- **THEN** standard error is `tq: The client file is a symbolic link; give the downloaded file itself.`
- **AND** the command exits with status 1 and no credentials file exists

#### Scenario: Connect never takes Google's addresses from the client file
- **GIVEN** the client file's `installed` object names its own `auth_uri`, `token_uri` and `redirect_uris` pointing at the fake Google's address `http://127.0.0.1:<other port>`
- **WHEN** the user runs `tq calendar connect --client-file <path>` and completes the sign-in
- **THEN** the printed link starts with `https://accounts.google.com/o/oauth2/v2/auth?` and its `redirect_uri` is the listener's address
- **AND** nothing reaches the address named in the client file

### Requirement: A refused sign-in leaves tq as it was
The system SHALL, when a connect is refused, make no change to the Google Calendar credentials file (it is unchanged, or still absent), SHALL close the listener, SHALL print one `tq: ` line on standard error in tq's own words, and SHALL exit with status 1. The line SHALL NOT hold Google's description text, a URL, the client file's path, a token, a code, a verifier or a secret; it MAY name the HTTP status and Google's short error code.

#### Scenario: A declined sign-in is refused
- **GIVEN** a stored client and a credentials file that holds no refresh token
- **WHEN** the user runs `tq calendar connect` and the browser's redirect with the right `state` carries `error=access_denied`
- **THEN** the browser page says `The sign-in was declined. You can close this tab; tq is not connected.`
- **AND** the last line of standard error is `tq: The sign-in was declined, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: A refused reconnect keeps the old sign-in
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID
- **WHEN** the user runs `tq calendar connect` and the browser's redirect with the right `state` carries `error=access_denied`
- **THEN** the last line of standard error is `tq: The sign-in was declined, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
- **AND** the command exits with status 1 and the credentials file is unchanged
- **AND** the listener's port no longer accepts a connection

#### Scenario: A pasted address from another sign-in is refused
- **GIVEN** a stored client
- **WHEN** the user runs `tq calendar connect` and pastes an address whose `state` is not this sign-in's
- **THEN** the last line of standard error is `tq: That address comes from another sign-in, so tq is not connected. Run tq calendar connect again and paste the address of this sign-in.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: A refused sign-in code is refused
- **GIVEN** a stored client and the fake Google answers the code with `invalid_grant` and a description text
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.`
- **AND** the description text appears nowhere in standard output or standard error
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: Google's server error refuses the connect
- **GIVEN** a stored client and the fake Google answers the code exchange with status 500
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: Google answered with an error (HTTP 500), so tq is not connected. Run tq calendar connect again later.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: A sign-in without the calendar permission is refused
- **GIVEN** a stored client and the fake Google's token answer lacks the scope `https://www.googleapis.com/auth/calendar.app.created`
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: The sign-in did not give tq access to its calendar, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: A disabled Calendar API is refused
- **GIVEN** a stored client and the fake Google answers the calendar creation with status 403 and the reason `accessNotConfigured`
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: The Google Calendar API is not enabled in your Google Cloud project. Enable it in the console, then run tq calendar connect again.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: Connect without the network is refused
- **GIVEN** a stored client and Google cannot be reached when tq exchanges the sign-in code
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.`
- **AND** the command exits with status 1 and the credentials file is unchanged

### Requirement: A reconnect keeps the client and the calendar
The system SHALL, when `tq calendar connect` runs with a client already stored, need no client file, reuse the stored calendar while the new sign-in can reach it, replace the stored client when `--client-file` is given (the new client being in the same Google Cloud project), replace the stored refresh token with the new one, and not revoke the old one.

#### Scenario: A reconnect needs no client file and keeps the calendar
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google can list events of that calendar
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** standard output ends with the line `Connected to Google Calendar again: tq kept the calendar "tq".`
- **AND** the fake Google's record shows no calendar creation and no revocation
- **AND** the credentials file holds the new refresh token and the same calendar ID
- **AND** the command exits with status 0

#### Scenario: A reconnect with a client file replaces the client
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and `desktop-client.json` holds a different client of the same Google Cloud project
- **WHEN** the user runs `tq calendar connect --client-file <path>` and the sign-in arrives
- **THEN** the printed link carries the new client's ID
- **AND** the credentials file holds the new client's ID and secret
- **AND** standard output ends with the reconnect line and then `You can delete the downloaded client file; tq keeps what it needs.`

### Requirement: A reconnect that cannot reach the old calendar makes a new one
The system SHALL, when Google answers the check of the stored calendar with 404 (tq cannot reach the calendar it used before), create a new calendar and say so. Any other failure of the check SHALL refuse the connect, as "A refused sign-in leaves tq as it was" says.

#### Scenario: A reconnect makes a new calendar when the old one cannot be reached
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google answers the check of that calendar with status 404
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** standard output ends with the line `Connected to Google Calendar: tq could not reach the calendar it used before (deleted, or in another Google account or project), so it created a new calendar "tq". If the old one still exists, you can delete it in Google.`
- **AND** the credentials file holds the new calendar ID
- **AND** the command exits with status 0

#### Scenario: A failed calendar check refuses the reconnect
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google answers the check of that calendar with status 500
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the last line of standard error is `tq: Google answered with an error (HTTP 500), so tq is not connected. Run tq calendar connect again later.`
- **AND** the command exits with status 1 and the credentials file is unchanged

### Requirement: The credentials file is readable by its owner only
The system SHALL keep the Google Calendar client, refresh token and calendar ID in a credentials file in the data folder that only its owner can read, and SHALL create it with those permissions.

#### Scenario: Connect creates the credentials file readable by its owner only
- **GIVEN** no credentials file exists
- **WHEN** the user runs `tq calendar connect --client-file <path>` and completes the sign-in
- **THEN** the credentials file exists with the permissions `600`

### Requirement: A credentials file that is unsafe or damaged is refused
The system SHALL refuse to use a credentials file that group or others can access, that belongs to another user, that is a symbolic link, or that is damaged, in `tq calendar connect` and `disconnect`. A refusal SHALL change nothing, send no request to Google, print one `tq: ` line on standard error and exit with status 1. A damaged file is the one exception: `tq calendar connect --client-file` replaces it, as a first connect would, after a sign-in that succeeds; until then it is unchanged.

#### Scenario: A credentials file that others can read is refused
- **GIVEN** the credentials file exists with the permissions `644`
- **WHEN** the user runs `tq calendar connect`
- **THEN** standard error is `tq: The Google Calendar credentials file <path> is refused: group or others have access to it (run: chmod 600 <path>).`
- **AND** the command exits with status 1, the file is unchanged, and the fake Google's record is empty

#### Scenario: Disconnect refuses a credentials file that others can read
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, with the permissions `644`
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard error is `tq: The Google Calendar credentials file <path> is refused: group or others have access to it (run: chmod 600 <path>).`
- **AND** the command exits with status 1, the file is unchanged, and the fake Google's record is empty

#### Scenario: A credentials file owned by another user is refused
- **GIVEN** the credentials file exists with the permissions `600` and belongs to a user other than the one running tq
- **WHEN** the user runs `tq calendar connect`
- **THEN** standard error is `tq: The Google Calendar credentials file <path> is refused: it belongs to another user.`
- **AND** the command exits with status 1, the file is unchanged, and the fake Google's record is empty

#### Scenario: A credentials file that is a symbolic link is refused
- **GIVEN** the credentials file is a symbolic link to another file
- **WHEN** the user runs `tq calendar connect`
- **THEN** standard error is `tq: The Google Calendar credentials file <path> is refused: it is a symbolic link.`
- **AND** the command exits with status 1 and the other file is unchanged

#### Scenario: A damaged credentials file is refused
- **GIVEN** the credentials file, with the permissions `600`, holds text that is not the expected JSON
- **WHEN** the user runs `tq calendar connect`
- **THEN** standard error is `tq: The Google Calendar credentials file <path> is damaged. Run tq calendar connect --client-file <path to the downloaded client file> to set it up again.`
- **AND** the command exits with status 1 and the file is unchanged

#### Scenario: Connect with a client file replaces a damaged credentials file
- **GIVEN** the credentials file, with the permissions `600`, holds text that is not the expected JSON, and the file `desktop-client.json` is a Google client file for a desktop application
- **WHEN** the user runs `tq calendar connect --client-file <path to desktop-client.json>` and the sign-in arrives
- **THEN** standard output ends with the line `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`, then `You can delete the downloaded client file; tq keeps what it needs.`
- **AND** the credentials file holds the new client, a refresh token and a calendar ID, with the permissions `600`
- **AND** the command exits with status 0

### Requirement: Disconnect revokes the sign-in and keeps the client
The system SHALL, on `tq calendar disconnect`, ask Google to revoke the refresh token first; once Google confirms, or answers with status 400 and the error `invalid_token` or `invalid_grant` (the token has already ended), it SHALL remove the refresh token and calendar ID from the credentials file, keep the client, and say the calendar stays in Google.

#### Scenario: Disconnect revokes the sign-in
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google confirms a revocation
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard output is `Disconnected from Google Calendar.`, then `The calendar "tq" stays in Google with its events; delete it there to remove the task titles.`, then `tq kept your Google client, so tq calendar connect needs no client file next time.`
- **AND** the fake Google's record shows one revocation of that refresh token
- **AND** the credentials file holds the client and no refresh token and no calendar ID
- **AND** the command exits with status 0

#### Scenario: Disconnect after the sign-in already ended still disconnects
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google answers the revocation with status 400 and the error `invalid_token`
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard output starts with `Disconnected from Google Calendar; the sign-in had already ended.` and then the two lines of the revoked case
- **AND** the credentials file holds the client and no refresh token and no calendar ID
- **AND** the command exits with status 0

### Requirement: Disconnect keeps the sign-in it cannot end and does nothing when not connected
The system SHALL keep the file and exit with status 1 when Google cannot be reached, fails, or answers a revocation with any other 400. It is not connected when no credentials file exists or the file holds no refresh token; disconnect then SHALL print one line, send no request to Google and exit with status 0. A connect after a disconnect SHALL need no client file.

#### Scenario: Disconnect keeps the sign-in when Google refuses the revocation
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and the fake Google answers the revocation with status 400 and the error `invalid_request`
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard error is `tq: Google refused to end the sign-in (HTTP 400, invalid_request), so tq is still connected. Try again later, or remove tq's access at https://myaccount.google.com/permissions.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: Disconnect without the network keeps tq connected
- **GIVEN** the credentials file holds a client, a refresh token and a calendar ID, and Google cannot be reached
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard error is `tq: Google could not be reached, so tq is still connected. Try again later, or remove tq's access at https://myaccount.google.com/permissions.`
- **AND** the command exits with status 1 and the credentials file is unchanged

#### Scenario: Disconnect when not connected does nothing
- **GIVEN** no credentials file exists
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard output is `tq is not connected to Google Calendar; nothing to do.`
- **AND** the command exits with status 0, no credentials file exists and the fake Google's record is empty

#### Scenario: A second disconnect does nothing
- **GIVEN** the credentials file holds a client and no refresh token
- **WHEN** the user runs `tq calendar disconnect`
- **THEN** standard output is `tq is not connected to Google Calendar; nothing to do.`
- **AND** the command exits with status 0, the fake Google's record is empty and the file still holds the client

#### Scenario: A connect after a disconnect needs no client file
- **GIVEN** the user has run `tq calendar disconnect` while connected
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the command exits with status 0 and the credentials file holds the same client and a new refresh token

### Requirement: No secret of a sign-in is printed
The system SHALL print the client secret, the refresh token, the sign-in code and the verifier on neither standard output nor standard error, in `tq calendar connect` and `tq calendar disconnect`.

#### Scenario: No secret of a sign-in reaches the output
- **GIVEN** a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake Google issues a fake refresh token and checks a fake code and verifier
- **WHEN** the user runs `tq calendar connect --client-file <path>`, completes the sign-in, and then runs `tq calendar disconnect`
- **THEN** standard output ends with the disconnect's three lines
- **AND** the fake client secret, the refresh token, the sign-in code and the verifier appear in neither standard output nor standard error
