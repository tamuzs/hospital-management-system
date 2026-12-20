import { DatePipe } from '@angular/common';
import { Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';

import { Vitals } from '../../../models/vitals';

@Component({
  selector: 'app-vitals-card',
  imports: [DatePipe, MatButtonModule, MatCardModule, MatIconModule],
  templateUrl: './vitals-card.html',
  styleUrl: './vitals-card.scss',
})
export class VitalsCard {
  // Required: Data from the patient-detail page.
  readonly latestVitals = input.required<Vitals | null>();
  // Optional: the patient-detail page passes its role check, if isn't sent it stays false.
  readonly canAddVitals = input(false);
  // Event to the page: addVitals.emit() on click runs the  patient-detail page openVitalsDialog(), which opens the dialog to add vitals.
  readonly addVitals = output();
}
