Feature: Connecting tq to Google Calendar
  Scenarios of the capability calendar-connection: `tq calendar connect` signs in through the
  browser or a pasted address and creates the calendar; `tq calendar disconnect` revokes it.
  The fake Google is a local server; the browser and the terminal are scripted.

  Scenario: A first connect with a client file creates the calendar
    Given no Google Calendar credentials file exists
    And the file `desktop-client.json` is a Google client file for a desktop application
    And the fake Google accepts the sign-in code
    When the user runs `tq calendar connect --client-file <client file>` and the browser's redirect `/?code=browser-code&scope=https://www.googleapis.com/auth/calendar.app.created&state=<state>&authuser=0` arrives with the right state
    Then standard output is the three lines of the sign-in message, then `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`, then `You can delete the downloaded client file; tq keeps what it needs.`
    And the browser's page says `Signed in to tq. You can close this tab and return to the terminal.`
    And the fake Google's record shows one calendar creation with the name `tq` and the description `Filled by tq from your tasks. Edits made here are overwritten, and deleting this calendar removes the tasks from Google.`
    And the fake Google's record shows no event written
    And the credentials file holds the client ID, the client secret, a refresh token and the calendar ID
    And the command exits with status 0

  Scenario: A pasted address completes the sign-in
    Given a stored client
    And the fake Google accepts the sign-in code
    When the user runs `tq calendar connect` and pastes the address `http://127.0.0.1:<port>/?state=<state>&code=pasted-code&scope=https://www.googleapis.com/auth/calendar.app.created` with the right state
    Then standard output ends with the line `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`
    And the command exits with status 0

  Scenario: The browser's sign-in wins over a line pasted at the same moment
    Given a stored client
    And the browser's redirect with the right state and a pasted address with a different code are both ready when the wait begins
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then the fake Google's record shows the code of the browser's redirect and not the pasted one
    And the command exits with status 0

  Scenario: A pasted line that is not the sign-in address is asked for again
    Given a stored client
    When the user runs `tq calendar connect` and pastes the line `hello`, and then pastes the address with the right state and a code
    Then standard error holds the line `That is not the address tq is waiting for; paste the whole address from the browser's address bar: ` once
    And the command exits with status 0

  Scenario: The listener ignores a request from another sign-in and keeps waiting
    Given a stored client
    And a request to the listener with a state that is not this sign-in's arrives before the right one
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then the other request is answered with status 400 and the text `This is not the sign-in tq is waiting for.`, and the answer does not contain its code
    And the wait goes on, the right redirect then completes the sign-in, and the command exits with status 0
    And the fake Google's record shows no use of the other request's code

  Scenario: Connect gives up when no sign-in arrives in time
    Given a stored client
    And no redirect and no pasted line arrive within the sign-in time limit
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then the last line of standard error is `tq: No sign-in arrived within 5 minutes, so tq is not connected. Run tq calendar connect again.`
    And the command exits with status 1
    And the listener's port is closed

  Scenario: An interrupted connect saves nothing
    Given the credentials file holds a client and no refresh token
    And no redirect and no pasted line have arrived
    When the user runs `tq calendar connect` and presses Ctrl-C during the wait
    Then standard error is the waiting prompt followed by one line end
    And the command exits with status 130
    And the credentials file is unchanged
    And the listener's port is closed

  Scenario: Connect names what it will send before it prints the link
    Given a stored client
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the first three lines of standard output are the sentence `tq will later send the titles and due times of your open tasks to a Google calendar named "tq"; edits made there will be overwritten.`, `Open this link in your browser and sign in:` and a link that starts with `https://accounts.google.com/o/oauth2/v2/auth?`
    And the link carries the scope `https://www.googleapis.com/auth/calendar.app.created`, a `code_challenge_method` of `S256`, and the listener's address as its `redirect_uri`
    And standard error holds the line `Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, paste the address from its address bar here: `

  Scenario: A first connect without a client file is refused
    Given no Google Calendar credentials file exists
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then standard error is `tq: tq has no Google client yet. Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.`
    And the command exits with status 1
    And no credentials file exists
    And the fake Google's record is empty

  Scenario: A client file for a web application is refused
    Given the file `desktop-client.json` holds a `web` entry in place of `installed`
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `tq: The client file is for a web application; create a client of type Desktop app in the Google Cloud console.`
    And the command exits with status 1
    And no credentials file exists

  Scenario: A client file holding a service account key is refused
    Given the file `desktop-client.json` holds a service account key
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `tq: The client file holds a service account key, not an OAuth client; create a client of type Desktop app in the Google Cloud console.`
    And the command exits with status 1
    And no credentials file exists

  Scenario Outline: A file that is not a Google client file is refused
    Given the file `desktop-client.json` is <content>
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `<message>`
    And the command exits with status 1
    And no credentials file exists

    Examples:
      | content                                                                       | message                                                                                                |
      | text that is not JSON                                                         | tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console. |
      | a JSON file of 65537 bytes                                                    | tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console. |
      | a JSON object with no installed entry                                         | tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console. |
      | a JSON file whose client ID and secret are not shaped like Google's           | tq: The client file's client ID or secret does not look like Google's; download the client's JSON again. |

  Scenario: A client file that does not exist is refused
    Given the path `missing-client.json` names no file
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `tq: The client file cannot be read: No such file or directory.`
    And the command exits with status 1
    And no credentials file exists
    And the client file's path appears in no output

  Scenario: A folder given as the client file is refused
    Given the path names a folder
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `tq: The client file is not a regular file; give the downloaded file itself.`
    And the command exits with status 1
    And no credentials file exists

  Scenario: A client file given as a symbolic link is refused
    Given `desktop-client-link.json` is a symbolic link to a valid client file
    When the user runs `tq calendar connect --client-file <client file>` and the wait goes as scripted
    Then standard error is `tq: The client file is a symbolic link; give the downloaded file itself.`
    And the command exits with status 1
    And no credentials file exists

  Scenario: Connect never takes Google's addresses from the client file
    Given the client file's `installed` object names its own `auth_uri`, `token_uri` and `redirect_uris` pointing at another fake Google's address
    When the user runs `tq calendar connect --client-file <client file>` and the sign-in arrives
    Then the printed link starts with `https://accounts.google.com/o/oauth2/v2/auth?` and its `redirect_uri` is the listener's address
    And nothing reaches the address named in the client file

  Scenario: A declined sign-in is refused
    Given a stored client
    When the user runs `tq calendar connect` and the browser's redirect with the right state carries `error=access_denied`
    Then the browser's page says `The sign-in was declined. You can close this tab; tq is not connected.`
    And the last line of standard error is `tq: The sign-in was declined, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: A refused reconnect keeps the old sign-in
    Given the credentials file holds a client, a refresh token and a calendar ID
    When the user runs `tq calendar connect` and the browser's redirect with the right state carries `error=access_denied`
    Then the last line of standard error is `tq: The sign-in was declined, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
    And the command exits with status 1
    And the credentials file is unchanged
    And the listener's port is closed

  Scenario: A pasted address from another sign-in is refused
    Given a stored client
    When the user runs `tq calendar connect` and pastes an address whose state is not this sign-in's
    Then the last line of standard error is `tq: That address comes from another sign-in, so tq is not connected. Run tq calendar connect again and paste the address of this sign-in.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: A refused sign-in code is refused
    Given a stored client
    And the fake Google answers the code with `invalid_grant` and a description text
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.`
    And the description text appears nowhere in standard output or standard error
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Google's server error refuses the connect
    Given a stored client
    And the fake Google answers the code exchange with status 500
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: Google answered with an error (HTTP 500), so tq is not connected. Run tq calendar connect again later.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: A sign-in without the calendar permission is refused
    Given a stored client
    And the fake Google's token answer lacks the scope `https://www.googleapis.com/auth/calendar.app.created`
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: The sign-in did not give tq access to its calendar, so tq is not connected. Run tq calendar connect again and allow access to the calendar.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: A disabled Calendar API is refused
    Given a stored client
    And the fake Google answers the calendar creation with status 403 and the reason `accessNotConfigured`
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: The Google Calendar API is not enabled in your Google Cloud project. Enable it in the console, then run tq calendar connect again.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Connect without the network is refused
    Given a stored client
    And Google cannot be reached when tq exchanges the sign-in code
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: A reconnect needs no client file and keeps the calendar
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google can list events of that calendar
    When the user runs `tq calendar connect` and the sign-in arrives
    Then standard output ends with the line `Connected to Google Calendar again: tq kept the calendar "tq".`
    And the fake Google's record shows no calendar creation and no revocation
    And the credentials file holds the new refresh token and the same calendar ID
    And the command exits with status 0

  Scenario: A reconnect with a client file replaces the client
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the file `desktop-client.json` holds a different client of the same Google Cloud project
    When the user runs `tq calendar connect --client-file <client file>` and the sign-in arrives
    Then the printed link carries the new client's ID
    And the credentials file holds the new client's ID and secret
    And standard output ends with the lines `Connected to Google Calendar again: tq kept the calendar "tq".` and `You can delete the downloaded client file; tq keeps what it needs.`

  Scenario: A reconnect makes a new calendar when the old one cannot be reached
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google answers the check of that calendar with status 404
    When the user runs `tq calendar connect` and the sign-in arrives
    Then standard output ends with the line `Connected to Google Calendar: tq could not reach the calendar it used before (deleted, or in another Google account or project), so it created a new calendar "tq". If the old one still exists, you can delete it in Google.`
    And the credentials file holds the new calendar ID
    And the command exits with status 0

  Scenario: A failed calendar check refuses the reconnect
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google answers the check of that calendar with status 500
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the last line of standard error is `tq: Google answered with an error (HTTP 500), so tq is not connected. Run tq calendar connect again later.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Connect creates the credentials file readable by its owner only
    Given no Google Calendar credentials file exists
    And the file `desktop-client.json` is a Google client file for a desktop application
    When the user runs `tq calendar connect --client-file <client file>` and the sign-in arrives
    Then the credentials file exists with the permissions `600`

  Scenario: A credentials file that others can read is refused
    Given the credentials file exists with the permissions `644`
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then standard error is `tq: The Google Calendar credentials file <path> is refused: group or others have access to it (run: chmod 600 <path>).`
    And the command exits with status 1
    And the credentials file is unchanged
    And the fake Google's record is empty

  Scenario: Disconnect refuses a credentials file that others can read
    Given the credentials file holds a client, a refresh token and a calendar ID, with the permissions `644`
    When the user runs `tq calendar disconnect`
    Then standard error is `tq: The Google Calendar credentials file <path> is refused: group or others have access to it (run: chmod 600 <path>).`
    And the command exits with status 1
    And the credentials file is unchanged
    And the fake Google's record is empty

  Scenario: A credentials file owned by another user is refused
    Given the credentials file exists with the permissions `600` and belongs to a user other than the one running tq
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then standard error is `tq: The Google Calendar credentials file <path> is refused: it belongs to another user.`
    And the command exits with status 1
    And the credentials file is unchanged
    And the fake Google's record is empty

  Scenario: A credentials file that is a symbolic link is refused
    Given the credentials file is a symbolic link to another file
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then standard error is `tq: The Google Calendar credentials file <path> is refused: it is a symbolic link.`
    And the command exits with status 1
    And the other file is unchanged

  Scenario: A damaged credentials file is refused
    Given the credentials file, with the permissions `600`, holds text that is not the expected JSON
    When the user runs `tq calendar connect` and the wait goes as scripted
    Then standard error is `tq: The Google Calendar credentials file <path> is damaged. Run tq calendar connect --client-file <path to the downloaded client file> to set it up again.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Connect with a client file replaces a damaged credentials file
    Given the credentials file, with the permissions `600`, holds text that is not the expected JSON
    And the file `desktop-client.json` is a Google client file for a desktop application
    When the user runs `tq calendar connect --client-file <client file>` and the sign-in arrives
    Then standard output ends with the line `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`, then `You can delete the downloaded client file; tq keeps what it needs.`
    And the credentials file holds the new client, a refresh token and a calendar ID, with the permissions `600`
    And the command exits with status 0

  Scenario: Disconnect revokes the sign-in
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google confirms a revocation
    When the user runs `tq calendar disconnect`
    Then standard output is `Disconnected from Google Calendar.`, then `The calendar "tq" stays in Google with its events; delete it there to remove the task titles.`, then `tq kept your Google client, so tq calendar connect needs no client file next time.`
    And the fake Google's record shows one revocation of that refresh token
    And the credentials file holds the client and no refresh token and no calendar ID
    And the command exits with status 0

  Scenario: Disconnect after the sign-in already ended still disconnects
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google answers the revocation with status 400 and the error `invalid_token`
    When the user runs `tq calendar disconnect`
    Then standard output starts with `Disconnected from Google Calendar; the sign-in had already ended.` and then the two lines of the revoked case
    And the credentials file holds the client and no refresh token and no calendar ID
    And the command exits with status 0

  Scenario: Disconnect keeps the sign-in when Google refuses the revocation
    Given the credentials file holds a client, a refresh token and a calendar ID
    And the fake Google answers the revocation with status 400 and the error `invalid_request`
    When the user runs `tq calendar disconnect`
    Then standard error is `tq: Google refused to end the sign-in (HTTP 400, invalid_request), so tq is still connected. Try again later, or remove tq's access at https://myaccount.google.com/permissions.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Disconnect without the network keeps tq connected
    Given the credentials file holds a client, a refresh token and a calendar ID
    And Google cannot be reached
    When the user runs `tq calendar disconnect`
    Then standard error is `tq: Google could not be reached, so tq is still connected. Try again later, or remove tq's access at https://myaccount.google.com/permissions.`
    And the command exits with status 1
    And the credentials file is unchanged

  Scenario: Disconnect when not connected does nothing
    Given no Google Calendar credentials file exists
    When the user runs `tq calendar disconnect`
    Then standard output is `tq is not connected to Google Calendar; nothing to do.`
    And the command exits with status 0
    And no credentials file exists
    And the fake Google's record is empty

  Scenario: A second disconnect does nothing
    Given the credentials file holds a client and no refresh token
    When the user runs `tq calendar disconnect`
    Then standard output is `tq is not connected to Google Calendar; nothing to do.`
    And the command exits with status 0
    And the fake Google's record is empty
    And the credentials file still holds the client

  Scenario: A connect after a disconnect needs no client file
    Given the user has run `tq calendar disconnect` while connected
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the command exits with status 0
    And the credentials file holds the same client and a new refresh token

  Scenario: No secret of a sign-in reaches the output
    Given a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake Google issues a fake refresh token and checks a fake code and verifier
    When the user runs `tq calendar connect --client-file <client file>`, completes the sign-in, and then runs `tq calendar disconnect`
    Then standard output ends with the disconnect's three lines
    And the fake client secret, the refresh token, the sign-in code and the verifier appear in neither standard output nor standard error
