## ADDED Requirements

### Requirement: A calendar command's trace holds no secret, client file path or Google text
A `tq calendar` command SHALL be traced like any command, without the value of `--client-file` or the file's path. A refused one SHALL be traced with the line the user saw as the `error`'s `message`, none of Google's description text and no `cause`: a calendar refusal is tq's own error, not one that came from another error (tq reports it in its own words). The client secret, the refresh token, the sign-in code and the verifier SHALL NOT appear in the trace file.

#### Scenario: A connect is traced without the client file's path
- **GIVEN** `TQ_TRACE` is `1` and a client file `desktop-client.json` for a desktop application
- **WHEN** the user runs `tq calendar connect --client-file <path>` and completes the sign-in
- **THEN** the trace line has `"cmd":"calendar"`, `"options":["--client-file"]`, `"words":2` and `"exit":0`
- **AND** the line does not contain the path or the file's name

#### Scenario: A refused connect is traced in tq's own words
- **GIVEN** `TQ_TRACE` is `1`, a stored client, and the fake Google answers the sign-in code with `invalid_grant` and a description text
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the trace line has `"exit":1` and an `error` whose `message` is `Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.`
- **AND** the `error` has no `cause`
- **AND** the description text appears nowhere in the trace file

#### Scenario: A calendar refusal without the network is traced with no cause
- **GIVEN** `TQ_TRACE` is `1`, a stored client, and the fake Google cannot be reached
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the trace line has `"exit":1` and an `error` with a `kind` and the `message` `Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.`
- **AND** the `error` has no `cause`

#### Scenario: No secret of a sign-in reaches the trace
- **GIVEN** `TQ_TRACE` is `1`, a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake Google issues a fake refresh token and checks a fake code and verifier
- **WHEN** the user runs `tq calendar connect --client-file <path>`, completes the sign-in, and then runs `tq calendar disconnect`
- **THEN** the trace file holds a line for each command
- **AND** the fake client secret, the refresh token, the sign-in code and the verifier appear nowhere in the trace file
