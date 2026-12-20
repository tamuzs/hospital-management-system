import { DatePipe } from '@angular/common';
import { Component, input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

import { HEALTH_PLAN_LABELS } from '../../../enums/health-plan';
import { SEX_LABELS } from '../../../enums/sex';
import { PatientDetail } from '../../../models/patient';

@Component({
  selector: 'app-personal-info-card',
  imports: [DatePipe, MatCardModule],
  templateUrl: './personal-info-card.html',
  styleUrl: './personal-info-card.scss',
})
export class PersonalInfoCard {
  readonly patient = input.required<PatientDetail>();

  protected readonly sexLabels = SEX_LABELS;
  protected readonly healthPlanLabels = HEALTH_PLAN_LABELS;
}
