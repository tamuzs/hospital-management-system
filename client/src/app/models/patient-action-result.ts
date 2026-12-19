import { TimelineEvent } from './timeline-event';

// Response of every patient action: what changed (item) + the timeline event it created.
export interface PatientActionResult<T> {
  item: T;
  timelineEvent: TimelineEvent;
}
