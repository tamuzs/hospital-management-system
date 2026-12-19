import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatDialog } from '@angular/material/dialog';
import { MatListModule } from '@angular/material/list';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatSnackBar } from '@angular/material/snack-bar';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { ConfirmDialog, ConfirmDialogData } from '../../components/common/confirm-dialog/confirm-dialog';
import { DiagnosisDialog } from '../../components/diagnosis-dialog/diagnosis-dialog';
import { PrescribeDialog } from '../../components/prescribe-dialog/prescribe-dialog';
import { VitalsDialog } from '../../components/vitals-dialog/vitals-dialog';
import { HEALTH_PLAN_LABELS } from '../../enums/health-plan';
import { Role } from '../../enums/role';
import { SEX_LABELS } from '../../enums/sex';
import { WARD_LABELS } from '../../enums/ward';
import { Medication, NewMedication } from '../../models/medication';
import { PatientDetail, UpdateDiagnosis } from '../../models/patient';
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
  protected canMarkGiven = computed(() => this.authService.hasRole(Role.DOCTOR, Role.NURSE));
  protected canChangeDiagnosis = computed(() => this.authService.hasRole(Role.DOCTOR));

  constructor() {
    this.load();
  }

  // After each action we reload the patient (one fast request) instead of updating the page by hand:
  // the server also creates a timeline event we don't have. In-place updates are worth it only when
  // reloading is slow, like the patient list (3s on purpose), which is why that list is kept in state.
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

  protected confirmMedicationGiven(medication: Medication): void {
    const data: ConfirmDialogData = { message: `Mark ${medication.name} as given now?`, confirmLabel: 'Mark given' };
    this.dialog
      .open(ConfirmDialog, { data })
      .afterClosed()
      .subscribe((confirmed: boolean | undefined) => {
        if (!confirmed) {
          return;
        }
        this.medicationService.markMedicationGiven(this.patientId, medication.id).subscribe({
          next: () => {
            this.snackBar.open(`${medication.name} marked as given`, undefined, { duration: 3000 });
            this.load();
          },
          error: () => this.snackBar.open('Could not mark the medication as given', undefined, { duration: 3000 }),
        });
      });
  }

  protected openChangeDiagnosisDialog(): void {
    this.dialog
      .open(DiagnosisDialog)
      .afterClosed()
      .subscribe((data: UpdateDiagnosis | undefined) => {
        if (!data) {
          return;
        }
        this.patientService.changePatientDiagnosis(this.patientId, data).subscribe({
          // No load() here: this endpoint returns the full updated patient (new diagnosis + timeline event),
          // so we show the response directly instead of asking the server for the same data again.
          next: (patient) => {
            this.patient.set(patient);
            this.snackBar.open('Diagnosis changed', undefined, { duration: 3000 });
          },
          error: () => this.snackBar.open('Could not change diagnosis', undefined, { duration: 3000 }),
        });
      });
  }
}
