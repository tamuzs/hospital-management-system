import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatIconModule } from '@angular/material/icon';
import { MatDialog } from '@angular/material/dialog';
import { MatListModule } from '@angular/material/list';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatTooltipModule } from '@angular/material/tooltip';
import { MatSnackBar } from '@angular/material/snack-bar';
import { RouterLink } from '@angular/router';
import { timeout } from 'rxjs';

import { PatientFormDialog } from '../../components/patient-form-dialog/patient-form-dialog';
import { Role } from '../../enums/role';
import { WARD_LABELS } from '../../enums/ward';
import { NewPatient } from '../../models/patient';
import { AuthService } from '../../services/auth.service';
import { PatientService } from '../../services/patient.service';

// The list endpoint is slow on purpose; after 15s we stop waiting and show an error with "Try again".
const REQUEST_TIMEOUT_MS = 15000;

@Component({
  imports: [
    DatePipe,
    RouterLink,
    MatButtonModule,
    MatCardModule,
    MatExpansionModule,
    MatIconModule,
    MatListModule,
    MatProgressBarModule,
    MatTooltipModule,
  ],
  templateUrl: './patient-list.html',
  styleUrl: './patient-list.scss',
})
export class PatientList {
  private patientService = inject(PatientService);
  private authService = inject(AuthService);
  private dialog = inject(MatDialog);
  private snackBar = inject(MatSnackBar);

  protected readonly wardLabels = WARD_LABELS;
  protected wardGroupedPatientList = this.patientService.wardGroupedPatientList;
  protected loading = signal(false);
  protected error = signal(false);
  protected canAddPatient = computed(() => this.authService.hasRole(Role.SECRETARY));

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
        next: () => this.loading.set(false),
        error: () => {
          this.error.set(true);
          this.loading.set(false);
        },
      });
  }

  protected openAddPatientDialog(): void {
    this.dialog
      .open(PatientFormDialog)
      .afterClosed()
      .subscribe((data: NewPatient | undefined) => {
        if (!data) {
          return;
        }
        this.patientService.addPatient(data).subscribe({
          next: (patient) => this.snackBar.open(`${patient.firstName} ${patient.lastName} added`, undefined, { duration: 3000 }),
          // 409 = national ID already used: show the server's message.
          error: (response) =>
            this.snackBar.open(response.status === 409 ? response.error.detail : 'Could not add the patient', undefined, {
              duration: 3000,
            }),
        });
      });
  }
}
