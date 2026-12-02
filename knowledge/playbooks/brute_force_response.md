# Brute Force Authentication Investigation Playbook
Status: approved starter content for MVP development. Scope: investigation and recommendations only.

## Investigation
1. Confirm alert time range and affected identity.
2. Count failed and successful authentication attempts.
3. Determine whether successful sign-in followed a burst of failures.
4. Identify source IP, ASN, geolocation and reputation using trusted telemetry.
5. Check whether the source targeted multiple accounts.
6. Review MFA and conditional-access outcomes, device identity and sign-in risk.
7. Review account privilege, business criticality and recent changes.
8. Correlate with other incidents and endpoint/network telemetry.

## Assessment
- Repeated failures alone do not prove compromise.
- A successful sign-in after repeated failures raises concern but must be validated.
- Do not infer IP reputation, geolocation or user intent when telemetry is absent.
- Record evidence gaps explicitly.
- Escalate privileged accounts and suspected successful compromise to a human analyst.

## Recommended response
Depending on verified evidence, recommend an authorized identity administrator review session
revocation, credential reset, MFA remediation or account containment. All recommendations
require human approval and execution through the organization's existing identity process.

## Closure
Record evidence, decision, reviewer, timestamps and follow-up actions. Do not close an incident
solely because an AI model produced a high-confidence classification.
