import { Component, computed, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatDialog } from '@angular/material/dialog';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatSnackBar } from '@angular/material/snack-bar';
import { MatTooltipModule } from '@angular/material/tooltip';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { ConfirmDialog, ConfirmDialogData } from '../../components/common/confirm-dialog/confirm-dialog';
import { DiagnosisDialog } from '../../components/diagnosis-dialog/diagnosis-dialog';
import { DiagnosisMedicationsCard } from '../../components/patient-detail/diagnosis-medications-card/diagnosis-medications-card';
import { PatientFormDialog } from '../../components/patient-form-dialog/patient-form-dialog';
import { PersonalInfoCard } from '../../components/patient-detail/personal-info-card/personal-info-card';
import { PrescribeDialog } from '../../components/prescribe-dialog/prescribe-dialog';
import { TimelineCard } from '../../components/patient-detail/timeline-card/timeline-card';
import { VitalsCard } from '../../components/patient-detail/vitals-card/vitals-card';
import { VitalsDialog } from '../../components/vitals-dialog/vitals-dialog';
import { Role } from '../../enums/role';
import { WARD_LABELS } from '../../enums/ward';
import { Medication, NewMedication } from '../../models/medication';
import { PatientDetail, DiagnosisChange, PersonalInfoChanges } from '../../models/patient';
import { TimelineEvent } from '../../models/timeline-event';
import { NewVitals } from '../../models/vitals';
import { AuthService } from '../../services/auth.service';
import { MedicationService } from '../../services/medication.service';
import { PatientService } from '../../services/patient.service';
import { VitalsService } from '../../services/vitals.service';

@Component({
  imports: [
    RouterLink,
    MatButtonModule,
    MatCardModule,
    MatIconModule,
    MatProgressBarModule,
    MatTooltipModule,
    PersonalInfoCard,
    VitalsCard,
    DiagnosisMedicationsCard,
    TimelineCard,
  ],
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
  private router = inject(Router);
  // The patient id comes from the URL: /patients/:id
  private patientId = Number(inject(ActivatedRoute).snapshot.paramMap.get('id'));

  // The template only sees this class's members, not the file's imports, so constants it uses are put here.
  protected readonly wardLabels = WARD_LABELS;
  protected patient = signal<PatientDetail | null>(null);
  protected loading = signal(false);
  protected error = signal('');
  protected justGivenMedicationId = signal<number | null>(null);

  // Buttons are shown only to roles the server allows (the server still checks every request).
  protected canAddVitals = computed(() => this.authService.hasRole(Role.DOCTOR, Role.NURSE));
  protected canPrescribe = computed(() => this.authService.hasRole(Role.DOCTOR));
  protected canMarkGiven = computed(() => this.authService.hasRole(Role.DOCTOR, Role.NURSE));
  protected canChangeDiagnosis = computed(() => this.authService.hasRole(Role.DOCTOR));
  protected canManagePatient = computed(() => this.authService.hasRole(Role.SECRETARY));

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

  // Updates the page from a patient action's response instead of reloading the whole patient every time:
  // changes = only the fields that changed, and the new event goes to the top of the timeline.
  // (this.patient()! in the actions is safe: their buttons exist only once the patient is loaded.)
  private updatePatientStateAfterAction(timelineEvent: TimelineEvent, changedPatientFields: Partial<PatientDetail>): void {
    this.patient.update((patient) => patient && { ...patient, ...changedPatientFields, timeline: [timelineEvent, ...patient.timeline] });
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
          next: ({ item, timelineEvent }) => {
            this.updatePatientStateAfterAction(timelineEvent, { latestVitals: item });
            this.snackBar.open('Vitals saved', undefined, { duration: 3000 });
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
          next: ({ item, timelineEvent }) => {
            this.updatePatientStateAfterAction(timelineEvent, { medications: [item, ...this.patient()!.medications] });
            this.snackBar.open('Medication prescribed', undefined, { duration: 3000 });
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
          next: ({ item, timelineEvent }) => {
            this.updatePatientStateAfterAction(timelineEvent, {
              medications: this.patient()!.medications.map((m) => (m.id === item.id ? item : m)),
            });
            this.snackBar.open(`${medication.name} marked as given`, undefined, { duration: 3000 });
            this.justGivenMedicationId.set(item.id);
            setTimeout(() => this.justGivenMedicationId.set(null), 800);
          },
          error: () => this.snackBar.open('Could not mark the medication as given', undefined, { duration: 3000 }),
        });
      });
  }

  protected openChangeDiagnosisDialog(): void {
    this.dialog
      .open(DiagnosisDialog)
      .afterClosed()
      .subscribe((data: DiagnosisChange | undefined) => {
        if (!data) {
          return;
        }
        this.patientService.changePatientDiagnosis(this.patientId, data).subscribe({
          next: ({ item, timelineEvent }) => {
            this.updatePatientStateAfterAction(timelineEvent, { diagnosis: item.diagnosis });
            this.snackBar.open('Diagnosis changed', undefined, { duration: 3000 });
          },
          error: () => this.snackBar.open('Could not change diagnosis', undefined, { duration: 3000 }),
        });
      });
  }

  protected openEditPatientDialog(): void {
    this.dialog
      .open(PatientFormDialog, { data: this.patient() })
      .afterClosed()
      .subscribe((changes: PersonalInfoChanges | undefined) => {
        if (!changes) {
          return;
        }
        this.patientService.updatePatient(this.patientId, changes).subscribe({
          next: ({ item, timelineEvent }) => {
            this.updatePatientStateAfterAction(timelineEvent, item);
            this.snackBar.open('Patient info saved', undefined, { duration: 3000 });
          },
          // 409 = national ID already used: show the server's message.
          error: (response) =>
            this.snackBar.open(response.status === 409 ? response.error.detail : 'Could not save the patient info', undefined, {
              duration: 3000,
            }),
        });
      });
  }

  protected confirmDeletePatient(): void {
    const { firstName, lastName } = this.patient()!;
    const data: ConfirmDialogData = {
      message: `Delete ${firstName} ${lastName} and all their records? This can't be undone.`,
      confirmLabel: 'Delete',
    };
    this.dialog
      .open(ConfirmDialog, { data })
      .afterClosed()
      .subscribe((confirmed: boolean | undefined) => {
        if (!confirmed) {
          return;
        }
        this.patientService.deletePatient(this.patientId).subscribe({
          next: () => {
            this.snackBar.open(`${firstName} ${lastName} deleted`, undefined, { duration: 3000 });
            this.router.navigate(['/']);
          },
          error: () => this.snackBar.open('Could not delete the patient', undefined, { duration: 3000 }),
        });
      });
  }
}
