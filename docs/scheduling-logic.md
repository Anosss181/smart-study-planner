# Scheduling Logic Documentation



## 1. Overview



The scheduling algorithm automatically generates study sessions based on lecture durations, upcoming exam deadlines, available study time, and existing study sessions.



Its main goal is to distribute study time efficiently while avoiding scheduling conflicts and prioritizing lectures with earlier exams.



## 2. Session Duration



The default study session duration is 60 minutes.



The algorithm checks that the session duration is greater than zero. If an invalid duration is provided, it raises a `ValueError`.



## 3. Exam Deadline Prioritization



The algorithm identifies the nearest exam date for each subject.



Pending lectures are sorted according to:

1. The nearest upcoming exam date.

2. Lecture ID when two lectures have the same exam deadline.



Lectures belonging to subjects without exams are placed after lectures with known exam dates.



## 4. Existing Study Time



Before generating new sessions, the algorithm calculates how many minutes have already been scheduled for each lecture.



This prevents the algorithm from scheduling more time than the lecture requires.



Completed lectures are excluded from scheduling.



## 5. Availability Preparation



The algorithm processes the user's available study time slots.



It performs the following operations:



- Converts dates and times into appropriate date and datetime objects.

- Ignores invalid time slots where the end time is not after the start time.

- Sorts availability slots by date and start time.

- Merges overlapping or directly connected slots on the same date.



## 6. Conflict Prevention



The algorithm checks existing study sessions against available time slots.



It identifies occupied time intervals and removes them from availability.



Only the remaining free time is used to generate new study sessions.



This prevents newly generated sessions from overlapping with existing sessions.



## 7. Study Session Allocation



For each pending lecture, the algorithm calculates the remaining study time:



`Remaining Time = Lecture Duration - Already Scheduled Minutes`



It then allocates available time slots to that lecture.



Each generated session uses the minimum of:



- The default session duration (60 minutes).

- The lecture's remaining duration.

- The available time in the current slot.



The algorithm also ensures that sessions are scheduled before the nearest exam date.



After generating a session, the available slot is updated so that the same time cannot be allocated again.



## 8. Insufficient Study Time



If the available time is not enough to complete a lecture, the algorithm records:



- The lecture ID.

- The remaining study time in minutes.



These lectures are returned in the `unscheduled` list so the application can inform the user.



## 9. Algorithm Output



The `generate_schedule()` function returns a dictionary containing two lists:



- `sessions`: Newly generated study sessions, including lecture ID, study date, start time, and end time.

- `unscheduled`: Lectures that still need study time, including lecture ID and remaining minutes.



## 10. Summary



The scheduling algorithm prioritizes lectures based on exam deadlines, considers existing study time, prepares available time slots, prevents scheduling conflicts, and divides study time into manageable sessions.



If there is insufficient available time, the algorithm reports the remaining study time instead of silently ignoring incomplete lectures.

