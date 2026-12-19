import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatDialog } from '@angular/material/dialog';
import { MatListModule } from '@angular/material/list';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatSnackBar } from '@angular/material/snack-bar';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { PrescribeDialog } from '../../components/prescribe-dialog/prescribe-dialog';
import { VitalsDialog } from '../../components/vitals-dialog/vitals-dialog';
import { HEALTH_PLAN_LABELS } from '../../enums/health-plan';
import { Role } from '../../enums/role';
import { SEX_LABELS } from '../../enums/sex';
import { WARD_LABELS } from '../../enums/ward';
import { NewMedication } from '../../models/medication';
import { PatientDetail } from '../../models/patient';
import { NewVitals } from '../../models/vitals';
import { AuthService } from '../../services/auth.service';
import { MedicationService } from '../../services/medication.service';
import { PatientService } from '../../services/patient.service';
import { VitalsService } from '../../services/vitals.service';

@Component({
  imports: [DatePipe, RouterLink, MatButtonModule, MatCardModule, MatListModule, MatProgressBarModule],
  templateUrl: './patient-detail.html',
  styleUrl: './patient-detail.scss',
})
export class PatientDetailPage {
  private patientService = inject(PatientService);
  private authService = inject(AuthService);
  private vitalsService = inject(VitalsService);
  private medicationService = inject(MedicationService);
  private dialog = inject(MatDialog);
  private snackBar = inject(MatSnackBar);
  // The patient id comes from the URL: /patients/:id
  private patientId = Number(inject(ActivatedRoute).snapshot.paramMap.get('id'));

  protected readonly wardLabels = WARD_LABELS;
  protected readonly sexLabels = SEX_LABELS;
  protected readonly healthPlanLabels = HEALTH_PLAN_LABELS;
  protected patient = signal<PatientDetail | null>(null);
  protected loading = signal(false);
  protected error = signal('');

  // Buttons are shown only to roles the server allows (the server still checks every request).
  protected canAddVitals = computed(() => this.authService.hasRole(Role.DOCTOR, Role.NURSE));
  protected canPrescribe = computed(() => this.authService.hasRole(Role.DOCTOR));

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

  protected openVitalsDialog(): void {
    this.dialog
      .open(VitalsDialog)
      .afterClosed()
      .subscribe((vitals: NewVitals | undefined) => {
        if (!vitals) {
          return;
        }
        this.vitalsService.addVitals(this.patientId, vitals).subscribe({
          next: () => {
            this.snackBar.open('Vitals saved', undefined, { duration: 3000 });
            this.load();
          },
          error: () => this.snackBar.open('Could not save vitals', undefined, { duration: 3000 }),
        });
      });
  }

  protected openPrescribeDialog(): void {
    this.dialog
      .open(PrescribeDialog)
      .afterClosed()
      .subscribe((medication: NewMedication | undefined) => {
        if (!medication) {
          return;
        }
        this.medicationService.prescribeMedication(this.patientId, medication).subscribe({
          next: () => {
            this.snackBar.open('Medication prescribed', undefined, { duration: 3000 });
            this.load();
          },
          error: () => this.snackBar.open('Could not prescribe the medication', undefined, { duration: 3000 }),
        });
      });
  }
}
