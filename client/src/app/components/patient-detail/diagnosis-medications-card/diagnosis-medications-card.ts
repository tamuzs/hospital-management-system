import { DatePipe } from '@angular/common';
import { Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatListModule } from '@angular/material/list';
import { MatTooltipModule } from '@angular/material/tooltip';

import { Medication } from '../../../models/medication';

@Component({
  selector: 'app-diagnosis-medications-card',
  imports: [DatePipe, MatButtonModule, MatCardModule, MatIconModule, MatListModule, MatTooltipModule],
  templateUrl: './diagnosis-medications-card.html',
  styleUrl: './diagnosis-medications-card.scss',
})
export class DiagnosisMedicationsCard {
  readonly diagnosis = input.required<string | null>();
  readonly medications = input.required<Medication[]>();
  readonly justGivenMedicationId = input.required<number | null>();
  readonly canChangeDiagnosis = input(false);
  readonly canPrescribe = input(false);
  readonly canMarkGiven = input(false);

  // No type: carries nothing, the page only runs its function.
  readonly changeDiagnosis = output();
  readonly prescribe = output();
  // Typed: carries the clicked medication to the page (it becomes confirmMedicationGiven's passed argument).
  readonly markGiven = output<Medication>();
}
