import { DatePipe } from '@angular/common';
import { Component, input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatListModule } from '@angular/material/list';

import { TimelineEvent } from '../../../models/timeline-event';

@Component({
  selector: 'app-timeline-card',
  imports: [DatePipe, MatCardModule, MatListModule],
  templateUrl: './timeline-card.html',
  styleUrl: './timeline-card.scss',
})
export class TimelineCard {
  readonly timelineEvents = input.required<TimelineEvent[]>();
}
