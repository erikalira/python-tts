# Spec Delta

## Purpose

Limits how much Fish Audio text each Discord user can have spoken per month, so that the operator's synthesis cost stays bounded.

## ADDED Requirements

### Requirement: Fish Audio text is metered per user
While premium is enabled, the system SHALL count the UTF-8 bytes of the text sent to `fish-audio` against the requesting user, across all servers, per UTC calendar month.

#### Scenario: Successful synthesis
- **WHEN** a user's `fish-audio` request with 120 bytes of text is synthesized
- **THEN** that user's usage for the current month grows by 120

#### Scenario: Synthesis fails
- **WHEN** generating the audio fails or times out
- **THEN** the usage does not grow

#### Scenario: Another engine
- **WHEN** the effective engine is not `fish-audio`
- **THEN** nothing is counted and no limit applies

#### Scenario: New month
- **WHEN** a new UTC month starts
- **THEN** the usage starts again from zero

### Requirement: Requests over the limit are refused
The system SHALL refuse with `quota_exceeded`, without calling the speech provider, a request whose text does not fit in what remains of the user's monthly limit (5,000 bytes by default, 30,000 with premium).

#### Scenario: Free user over the limit
- **WHEN** a free user with 4,990 bytes used asks for 20 bytes
- **THEN** the request is refused and the reply says how to subscribe or use another engine

#### Scenario: Premium user over the limit
- **WHEN** a premium user has no remaining bytes
- **THEN** the reply says when the quota renews and does not offer a subscription

#### Scenario: Concurrent requests
- **WHEN** one user's requests are processed at the same time in several servers
- **THEN** the total counted never exceeds the limit

#### Scenario: Accepted and later over the limit
- **WHEN** a queued request was accepted but no longer fits when it is generated
- **THEN** it is dropped as `quota_exceeded`, without calling the provider and without a reply

#### Scenario: Usage cannot be recorded
- **WHEN** the usage store fails before generation
- **THEN** the speech provider is not called

### Requirement: Premium disabled keeps current behavior
When payment is not configured, the system SHALL NOT meter or limit any request.

#### Scenario: No payment configuration
- **WHEN** the bot starts without Stripe settings
- **THEN** `fish-audio` requests behave as before and `/premium` says it is unavailable
