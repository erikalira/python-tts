# Spec Delta

## Purpose

Keeps a damaged or malformed stored audio request from being processed or from
holding back the other requests queued for the same guild.

## ADDED Requirements

### Requirement: Malformed stored audio requests are discarded
When a stored audio request cannot be read, or holds a value of a type the system
cannot use, the system SHALL remove it from the queue without delivering it and
SHALL log an error naming the item and the problem. The log MUST NOT contain the
request text.

#### Scenario: Value of the wrong type
- **WHEN** a stored request holds a non-numeric channel identifier
- **THEN** it is not delivered, it is removed from the queue, and an error names the item and the field

#### Scenario: Unreadable content
- **WHEN** a stored request is not valid structured data or lacks its identifier or request body
- **THEN** it is removed from the queue and an error is logged

### Requirement: Valid requests continue past a malformed one
The system SHALL treat a discarded request as absent, so that queue consumption,
status and cleanup continue with the remaining requests.

#### Scenario: Malformed request at the head of the queue
- **WHEN** the oldest queued request is malformed and a valid one follows it
- **THEN** the valid request is the next one delivered

#### Scenario: Queue status with a malformed request
- **WHEN** queue status is requested and one stored request is malformed
- **THEN** the status lists the valid requests and succeeds

### Requirement: Well-formed requests are unaffected
The system SHALL keep accepting every request it accepts today whose values are
usable, including absent optional values and numbers it already converts from
text.

#### Scenario: Request stored before this change
- **WHEN** a request written by the previous version is read
- **THEN** it is delivered as before
