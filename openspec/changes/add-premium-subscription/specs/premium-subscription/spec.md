# Spec Delta

## Purpose

Lets a Discord user pay a recurring monthly subscription for a larger Fish Audio quota, and cancel it at any time.

## ADDED Requirements

### Requirement: User can subscribe
The system SHALL give the invoking user a hosted checkout link for a monthly recurring subscription, in a reply only that user can see.

#### Scenario: Free user subscribes
- **WHEN** a free user runs the subscribe command
- **THEN** the user receives a private checkout link

#### Scenario: Already premium
- **WHEN** a premium user runs the subscribe command
- **THEN** no second subscription is offered and the manage option is shown

#### Scenario: Subscription not yet ended
- **WHEN** a user whose subscription is past due, unpaid, incomplete or paused runs the subscribe command
- **THEN** no second subscription is offered and the manage option is shown

#### Scenario: Provider unreachable on subscribe
- **WHEN** the provider cannot confirm the user's subscriptions
- **THEN** no checkout link is given

#### Scenario: Repeated commands
- **WHEN** a user repeats a premium command within the cooldown, in any server
- **THEN** the provider is not called again

### Requirement: User can cancel at any time
The system SHALL give a subscriber a private link to manage or cancel the subscription, without contacting the operator.

#### Scenario: Cancellation
- **WHEN** a subscriber cancels
- **THEN** premium stays until the end of the paid period and no further charge is made

### Requirement: Premium follows the payment provider
The system SHALL treat a user as premium only while the payment provider reports an active subscription for that user.

#### Scenario: Payment just completed
- **WHEN** a user who is over the free limit completes payment and tries again after one minute
- **THEN** the request is accepted

#### Scenario: Renewal payment fails
- **WHEN** the provider reports the subscription as past due, unpaid or canceled
- **THEN** the user has the free limit again within 10 minutes

#### Scenario: Provider unreachable
- **WHEN** the provider cannot be reached
- **THEN** a status known for less than 24 hours is used, and otherwise the user is treated as free

### Requirement: Users can see their usage
The system SHALL show a user, privately, the plan, the bytes used and remaining this month, and when the quota renews.

#### Scenario: Status
- **WHEN** a user runs the status command
- **THEN** the reply shows those four items in the user's language

### Requirement: Live billing is gated on Fish Audio permission
The system MUST NOT start with a live payment key while a free Fish Audio model is configured, unless the operator has declared that written commercial permission exists.

#### Scenario: Live key with free model
- **WHEN** the key is live, the model ends in `-free` and no permission is declared
- **THEN** startup fails with a message naming the setting

#### Scenario: Test key
- **WHEN** the key is a test key
- **THEN** startup proceeds with any model

#### Scenario: Full secret key
- **WHEN** the key is a live secret key that is not restricted
- **THEN** startup fails with a message naming the setting

### Requirement: Payment credentials stay private
The system MUST NOT write the payment key, checkout links or portal links to logs, traces, queue items or replies visible to others.

#### Scenario: Provider error
- **WHEN** the provider rejects a call
- **THEN** the logged and displayed message contains no key and no session link
