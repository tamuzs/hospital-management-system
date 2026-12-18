import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatListModule } from '@angular/material/list';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { RouterLink } from '@angular/router';
import { timeout } from 'rxjs';

import { WARD_LABELS } from '../../enums/ward';
import { WardGroup } from '../../models/patient';
import { PatientService } from '../../services/patient.service';

// The list endpoint is slow on purpose; after 15s we stop waiting and show an error with "Try again".
const REQUEST_TIMEOUT_MS = 15000;

@Component({
  selector: 'app-patient-list',
  imports: [DatePipe, RouterLink, MatButtonModule, MatCardModule, MatExpansionModule, MatListModule, MatProgressBarModule],
  templateUrl: './patient-list.html',
  styleUrl: './patient-list.scss',
})
export class PatientList {
  private patientService = inject(PatientService);

  protected readonly wardLabels = WARD_LABELS;
  protected groups = signal<WardGroup[]>([]);
  protected loading = signal(false);
  protected error = signal(false);

  constructor() {
    this.load();
  }

  protected load(): void {
    this.loading.set(true);
    this.error.set(false);

    this.patientService
      .getPatientsByWard()
      .pipe(timeout(REQUEST_TIMEOUT_MS))
      .subscribe({
        next: (groups) => {
          this.groups.set(groups);
          this.loading.set(false);
        },
        error: () => {
          this.error.set(true);
          this.loading.set(false);
        },
      });
  }
}
