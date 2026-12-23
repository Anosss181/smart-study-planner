
# Scheduling Logic Documentation

## 1. Overview

The Smart Study Planner generates study sessions based on the authenticated user's lectures, exam deadlines, availability, and scheduling preferences.

Phase 2 extends the scheduling workflow with:
- User-specific schedule generation.
- Multiple weekly availability slots.
- Date-specific availability exceptions.
- Configurable study session and break durations.
- Smart rescheduling of incomplete sessions.
- Preservation of completed sessions.
- Exam deadline prioritization.
- Prevention of past sessions and scheduling conflicts.
- Reporting of unscheduled study time.

## 2. User-Specific Scheduling

The `/schedule` route uses the authenticated user's ID to retrieve:
- Lectures and exams.
- Weekly availability.
- Direct-date availability.
- Date-specific availability exceptions.
- Existing study sessions.
- Study preferences.

Database operations are scoped to the current user. When new sessions are saved, their lectures must belong to that same user.

## 3. Availability Preparation

The `prepare_availability()` function builds the available time slots.

### 3.1 Weekly Availability

The algorithm retrieves the user's recurring weekly availability rules and applies matching rules to each date in the scheduling range.

Multiple availability slots can be used on the same day.

### 3.2 Direct-Date Availability

The algorithm also considers availability entered for specific dates, provided that:
- The date is valid and within the scheduling range.
- The end time is later than the start time.
- The date does not have a date-specific exception.
- The slot has not already expired.

### 3.3 Date-Specific Exceptions

Exceptions take priority over recurring weekly availability.

Supported exception types:

- **Unavailable:** No availability is added for that date.
- **Override:** The exception's time slots replace the recurring weekly availability for that date.


When an exception exists, both direct-date availability and normal weekly availability are suppressed for that date.

- An unavailable exception adds no availability.
- An override exception adds only its own time slots, replacing the normal weekly availability.


### 3.4 Scheduling Date Range and Past-Time Prevention

The preparation process starts from the current date.

The scheduling range extends to the latest valid exam date. If there are no valid exams, it uses a 30-day range.

Past dates are ignored. For the current date, availability starts no earlier than the current time. Expired slots are excluded.

## 4. Scheduling Preferences

The scheduler uses the authenticated user's saved preferences.

### 4.1 Study Session Duration

The default session duration is 60 minutes.

The allowed range is 15–180 minutes.

Each generated session uses the minimum of:
- Configured session duration.
- Remaining lecture duration.
- Available time in the current slot.

### 4.2 Break Duration

The default break duration is 10 minutes.

The allowed range is 0–60 minutes.

Break time is respected between generated sessions and is also considered when removing occupied time from availability.

Invalid session or break durations raise a `ValueError`.

## 5. Exam Deadline Prioritization

The scheduler identifies the nearest valid exam date for each subject.

Pending lectures are sorted by:
1. Nearest exam date.
2. Lecture ID when exam dates are equal.

Lectures without a valid exam date are placed after lectures with known exam dates.

A lecture is scheduled only in slots whose dates are before its nearest exam deadline.

## 6. Existing and Completed Sessions

The schedule route retrieves the current user's existing study sessions and passes completed sessions to `generate_schedule()`.

The scheduler:
- Counts completed session minutes toward the lecture's already scheduled time.
- Treats completed sessions as occupied time.
- Does not include completed lectures among pending lectures.

This prevents completed work from being scheduled again.

## 7. Availability Slot Processing and Conflict Prevention

Before allocating sessions, the scheduler:
1. Parses and validates availability dates and times.
2. Ignores invalid or past slots.
3. Adjusts current-day slots to start no earlier than the current time.
4. Sorts slots by date and start time.
5. Merges overlapping or directly connected slots on the same date.
6. Removes time occupied by existing completed sessions, including the configured break duration.

Generated sessions advance the available slot by the session duration and required break.

The scheduler also tracks the end of generated sessions on each date to respect breaks across different availability slots.

These steps prevent newly generated sessions from overlapping with completed sessions or one another.

## 8. Smart Rescheduling

When the user requests schedule generation again, the route:
1. Loads the user's latest lectures, exams, availability, exceptions, and preferences.
2. Retrieves the user's existing study sessions.
3. Passes completed sessions to the scheduler.
4. Generates a new schedule using the latest data.
5. Calls `replace_incomplete_study_sessions()` to replace the user's incomplete sessions.

The database operation:
- Deletes only incomplete sessions belonging to the current user.
- Preserves completed sessions.
- Inserts the newly generated sessions only for lectures owned by that user.
- Uses a database transaction to keep the replacement operation consistent.
- Rolls back the transaction if an error occurs.

Repeated schedule generation therefore replaces previous incomplete sessions instead of accumulating duplicates.

## 9. Insufficient Study Time

If the available time before an exam deadline is insufficient to complete a lecture, the scheduler records:
- The lecture ID.
- The remaining study time in minutes.

These records are returned in the `unscheduled` list.

## 10. Algorithm Output

`generate_schedule()` returns a dictionary containing:

- `sessions`: Newly generated sessions, including lecture ID, study date, start time, and end time.
- `unscheduled`: Lectures with remaining study time that could not be scheduled, including lecture ID and remaining minutes.

## 11. Summary

The Phase 2 scheduling workflow combines user-specific availability, date-specific exceptions, configurable session and break durations, and exam deadline prioritization.

It preserves completed sessions, replaces incomplete sessions during rescheduling, avoids past and occupied time slots, prevents newly generated overlaps, and reports any remaining unscheduled study time.
