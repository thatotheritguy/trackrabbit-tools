# Track Rabbit API map

Base `https://www.trackrabbit.com/api`; auth header `x-api-key: <token>`; responses are wrapped `{"response": ..., "errors": [...]}`. Dates in report queries are `MM-dd-yyyy`, endDate exclusive, paging from 0. Full spec: `/swagger/v1/swagger.json` (441 paths, 2026-12).

## Safe reads (GET)

| What | Endpoint |
| --- | --- |
| Am I authenticated / which orgs | `/User/loggedIn`, `/User/me` (`organizationsWhereAdmin` = org ids), `/User/{id}/organizations` |
| Org's events | `/Organization/manage/{org}/events/{past\|ongoing\|upcoming\|cancelled}` (paged) |
| Wizard step layout | `/Event/manage/{id}/edit/steps` |
| Create step (name, location, wizard flags) | `/Event/manage/{id}/create` |
| Details (descriptions, type, docs, CTA) | `/Event/manage/{id}/details` |
| Dates | `/Event/manage/{id}/eventDates` |
| Registrant logic (late fee, suspend, lock, required info) | `/Event/manage/{id}/registrantLogic` |
| Registration options / run groups / fees / classes / auto discount | `/Event/manage/{id}/runGroups` |
| Vehicle info | `/Event/manage/{id}/vehicleInfo` |
| Guests (second driver) | `/Event/manage/{id}/guests` |
| Questions | `/Event/manage/{id}/additionalQuestions` |
| Addons | `/Event/manage/{id}/addons` |
| Insurance | `/Event/manage/{id}/insurance` |
| Terms (waiver, supplementary, cancellation) | `/Event/manage/{id}/terms` |
| Registered drivers / teams / in-progress | `/Event/manage/{id}/registeredDrivers`, `/registeredTeams`, `/inProgressRoster` |
| Available export reports | `/Event/manage/{id}/exports` |
| Message groups (read) | `/Event/manage/{id}/messageBlastGroups` |
| Org reports | `/Organization/{org}/report/{event/registrationCount\|rungroupCount\|transactions\|registrants\|attendance\|membershipTransactions}` |

`reports/pull.py` wraps the report and roster reads; `scripts/event_config.py` wraps the wizard-step reads.

## Writes that exist - DO NOT CALL without explicit user approval for that exact action

- Event build: `POST /Event/manage/{orgId}` (new draft), `POST /Event/manage/{id}/clone`, `PUT /Event/manage/{id}/{create|details|registrantLogic|runGroups|runGroup|vehicleInfo|guests|additionalQuestions|addons|insurance|terms|advertisements}`, `PUT /Event/manage/{id}/publish` (goes public), `POST /Event/cancel/{id}`, `DELETE /Event/{id}`.
- Messaging: `POST /Event/manage/{id}/MessageBlast` (sends SMS/email to registrants).
- Gate: `POST /Event/manage/{id}/gate/...` (check-in), `.../gate/close`.
- Money: `/Registration/{id}/cancelByAdmin`, `/refundApprove`, `/payment/capture`, `/onsitePayment/*`, `POST|PUT /User/manage/{id}/credit`.
- Members: `/Organization/{id}/license/{userId}` (POST/PUT/DELETE), `/member/approve|deny`, `/admin/{userId}` DELETE, blocklist.
- Tokens: `POST /User/tokens` (only via `reports/get_token.py`, `mac/get_token.sh` or `windows/get_token.ps1`, run by the user), `DELETE /User/tokens/{id}`.
- Several "excel" exports are POST (`/roster/excel`, `/registrant/excel`, `/addons/excel`, `/timingRoster/excel`, ...). They likely don't change data, but they are POST - ask before using.

## Cloning and editing notes (learned from real builds, late 2026)

- `POST /Event/manage/{id}/clone` creates an **unpublished** copy named `CLONE of <name>` and returns the new id. Find it under `/Organization/manage/{org}/events/unpublished`.
- The clone resets every date to a placeholder (event start about 30 days out, registration opening about 11 days out) and adds a $0 cancellation-fee row at that placeholder date. Set all dates again.
- It copies the source's **final** state. If the source event had late-cutoff edits (lowered discounts, locked registrations, raised fees), undo them on the copy.
- It drops **Discountable** on every run group. Set it back where your org uses it.
- Documents, image, classes, fees, add-ons and terms text are copied. Replace posters and schedules by hand.
- Updates work by sending back what a GET returns, with only the needed fields changed, via `PUT /Event/manage/{id}/{create|registrantLogic|runGroups|guests|details|additionalQuestions|terms}`. The PUT models are the `EventStep*Model` types in the swagger spec. Dates are set through `registrantLogic`.
- To add a question, `POST .../additionalQuestions` (no body) creates an empty slot, then PUT the full list.
- The event details page already shows the Terms step's cancellation policy, so don't repeat it in the long description or it shows twice.
- Track Rabbit keeps no edit history for events. Dump an event (`event_config.py dump`) before changing it if you may need the old values.
- Some things can't be done through the API (for example renaming an add-on product); give the user website click-paths for those.
