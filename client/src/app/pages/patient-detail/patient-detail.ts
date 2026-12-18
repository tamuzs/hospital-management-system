import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatListModule } from '@angular/material/list';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { HEALTH_PLAN_LABELS } from '../../enums/health-plan';
import { SEX_LABELS } from '../../enums/sex';
import { WARD_LABELS } from '../../enums/ward';
import { PatientDetail } from '../../models/patient';
import { PatientService } from '../../services/patient.service';

@Component({
  selector: 'app-patient-detail',
  imports: [DatePipe, RouterLink, MatButtonModule, MatCardModule, MatListModule, MatProgressBarModule],
  templateUrl: './patient-detail.html',
  styleUrl: './patient-detail.scss',
})
export class PatientDetailPage {
  private patientService = inject(PatientService);
  // The patient id comes from the URL: /patients/:id
  private patientId = Number(inject(ActivatedRoute).snapshot.paramMap.get('id'));

  protected readonly wardLabels = WARD_LABELS;
  protected readonly sexLabels = SEX_LABELS;
  protected readonly healthPlanLabels = HEALTH_PLAN_LABELS;
  protected patient = signal<PatientDetail | null>(null);
  protected loading = signal(false);
  protected error = signal('');

  constructor() {
    this.load();
  }

  protected load(): void {
    this.loading.set(true);
    this.error.set('');

    this.patientService.getPatient(this.patientId).subscribe({
      next: (patient) => {
        this.patient.set(patient);
        this.loading.set(false);
      },
      error: (response) => {
        this.error.set(response.status === 404 ? 'Patient not found.' : 'Could not load the patient.');
        this.loading.set(false);
      },
    });
  }
}
