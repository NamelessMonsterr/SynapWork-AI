# Merit System V1

## Product purpose

SynapWork AI exists to reduce post-offer onboarding delay and improve role assignment quality by combining:

- automated verification
- structured onboarding evidence
- privacy-safe merit scoring
- project-aligned assignment
- reward and promotion support from explainable work evidence

The platform exists to answer one operational question clearly:

> After the offer letter is signed, how do we verify the employee quickly, ramp them into the right project, and evaluate contribution fairly without violating privacy?

The system is not a surveillance product. It must not rely on keystrokes, screen monitoring, webcam tracking, idle detection, or similar invasive signals.

## Core principle

Merit must be computed from visible work evidence, not manager preference.

Human stakeholders may define work, add context, and approve rewards or promotion outcomes, but they must not directly edit the merit score.

## Judge-facing product framing

SynapWork AI is not a generic HR dashboard.

It is a fast-onboarding and merit-intelligence system that:

- automates degree, identity, and certification verification
- reduces HR review effort to exception handling
- assigns employees toward the project and role where they can contribute fastest
- measures contribution through visible work evidence instead of surveillance
- supports rewards and promotion review with explainable long-term consistency

## Authority model

### System authority

The system computes:

- merit score
- factor-level contributions
- leaderboard rank
- monthly award eligibility
- consistency trend
- promotion readiness evidence
- explanation text

### HR / manager authority

HR or managers may:

- create tasks
- define expected duration
- define due date
- define task weight
- define task complexity
- define project role needs
- add structured contextual notes
- request exception review
- approve rewards
- approve promotion outcomes

HR or managers may not:

- directly increase or decrease merit score
- manually change leaderboard position
- silently override system ranking

## Merit scoring model

### Total score

Total merit score = 100 points.

### Weights

- Reliability - 25
- Deadline Adherence - 15
- Quality / Review Outcome - 20
- Collaboration - 10
- Learning / Onboarding - 10
- Consistency - 10
- Recognition - 5
- Initiative - 5

## Factor definitions

### 1. Reliability - 25

Measures whether assigned work is completed reliably across the scoring window.

Inputs:

- completed tasks / assigned tasks
- reopened work count
- abandoned or stale tasks

### 2. Deadline Adherence - 15

Measures timeliness against explicit due times and expected duration.

Inputs:

- due timestamp
- submitted / completed timestamp
- expected duration
- lateness severity

Rules:

- on-time completion gets full credit
- minor lateness gets partial deduction
- major lateness gets stronger deduction
- early completion does not automatically give bonus points

### 3. Quality / Review Outcome - 20

Measures whether delivered work meets review expectations.

Inputs:

- accepted / rejected / rework requested
- review quality score
- issue count after completion

Rule:

Fast low-quality work must not outrank solid on-time work.

### 4. Collaboration - 10

Measures meaningful team contribution without surveillance.

Allowed inputs:

- documented peer collaboration on tasks
- review participation
- mentorship activity captured in structured work events

Not allowed:

- message volume
- online presence time
- keystrokes

### 5. Learning / Onboarding - 10

Measures structured growth and onboarding readiness.

Inputs:

- onboarding module completion
- assessment progress
- role-readiness evidence

### 6. Consistency - 10

Measures repeatability across time.

Inputs:

- rolling 30-day variance
- rolling 90-day trend
- repeated deadline or quality failures

### 7. Recognition - 5

Measures validated peer recognition.

Rules:

- capped influence
- unique recognizer normalization
- reciprocal-spam resistance

### 8. Initiative - 5

Measures structured evidence of ownership beyond minimum assigned work.

Inputs:

- exceptional contribution notes
- accepted scope expansion
- documented blocker resolution outside assigned baseline

## Task scoring rules

Every scored task must include:

- expected duration
- due timestamp
- complexity
- weight
- review outcome

### Task complexity

Required values:

- low
- medium
- high
- critical

### Task weight

Required values:

- low
- medium
- high
- critical

Complexity and weight are required so the system does not treat trivial work and high-impact work as equivalent.

### Project context

Where possible, every scored task should also carry:

- project_id
- role_track
- project_phase

This ensures that merit evidence can later support:

- project-role assignment
- promotion readiness by role track
- proof of work consistency inside a real delivery context

## Time scoring rules

Time is part of merit, but not the sole driver.

### Allowed rule set

- early and accepted: no automatic bonus by default
- on time and accepted: full time credit
- slightly late: mild deduction
- materially late: stronger deduction
- late with poor quality: compounded penalty through both time and quality factors

## Context note governance

### Allowed note types

- delivery_blocker
- scope_change
- external_dependency_delay
- exceptional_contribution
- mentorship_contribution
- leave_context
- promotion_context
- quality_override_review

### Note behavior

Notes are advisory evidence only.

They may:

- explain outlier results
- trigger review
- support reward approval
- support promotion review

They may not:

- directly add points
- directly remove points
- directly alter rank

## Exception handling

If a contextual note changes any downstream decision, the system must log:

- note author
- note type
- target task or employee
- reason
- whether review was accepted or rejected
- resulting decision change

Any exception must be:

- explicit
- attributable
- reviewable
- logged

## Reward model

Rewards must be approval-based after score qualification, not automatic score effects.

### Example rewards

- half day off
- one day off
- recognition badge
- learning stipend priority
- project-choice priority
- promotion review eligibility
- internal spotlight / employee-of-the-month feature

### Rule

Merit score qualifies an employee for reward consideration.
It does not directly grant the reward without approval.

## Monthly award model

### Employee of the Month

Employee of the Month must be based on:

- 30-day merit score
- minimum consistency threshold
- no unresolved integrity or fairness review
- manager / HR approval after score qualification

The system should show:

- rank
- merit score band
- top evidence factors
- why the employee qualified

The system should not show:

- a hidden manager-only override
- unexplained score jumps
- rank changes with no attributable cause

## Leaderboard model

### Windows

- 7-day operational view
- 30-day leaderboard view
- 90-day consistency view

### Usage

- monthly leaderboard: 30-day score
- employee of the month: 30-day score plus approval
- promotion readiness: 90-day consistency and evidence

## Promotion readiness

Promotion must not be based on a single monthly score.

The promotion panel should show:

- 90-day merit trend
- consistency index
- quality reliability
- deadline reliability
- collaboration pattern
- learning progression
- role-readiness gap
- fairness / confidence signal

## Project-role assignment support

New-joiner assignment should use:

- verified credentials
- onboarding assessment evidence
- current project needs
- required role skills
- early merit / readiness signals once enough work evidence exists

The system should recommend:

- best-fit project
- best-fit role inside that project
- why the fit exists
- what gaps remain before full allocation

This recommendation must stay explainable and must not be based on hidden behavioral surveillance.

## Privacy constraints

The following inputs are forbidden:

- keystroke logging
- webcam tracking
- passive screen capture
- idle detection
- location surveillance
- message-content surveillance

The system must remain privacy-safe and evidence-based.

## Judge-facing summary

SynapWork AI speeds up onboarding and project assignment by automating verification, capturing structured work evidence, and producing an explainable merit score that supports rewards, leaderboard recognition, and promotion readiness without violating employee privacy.
