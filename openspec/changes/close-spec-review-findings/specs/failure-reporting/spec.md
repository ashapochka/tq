## REMOVED Requirements

### Requirement: A watch cut off by a closed pipe has counted its reminders
**Reason**: How reminders are counted belongs to task-reminders (F-06 of the spec review of 2026-12-02); the requirement moves there whole. Its quiet end with exit status 141 already follows "A closed output pipe ends quietly", which stays here.
**Migration**: None: the behavior is unchanged.
