import { Component, inject } from '@angular/core';
import { AbstractControl, FormBuilder, ReactiveFormsModule, ValidationErrors, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { HEALTH_PLAN_LABELS, HealthPlan } from '../../enums/health-plan';
import { SEX_LABELS, Sex } from '../../enums/sex';
import { WARD_LABELS, Ward } from '../../enums/ward';
import { NewPatientPersonalInfo } from '../../models/patient';
import { notBlank } from '../../utils/validators';

const today = new Date().toISOString().slice(0, 10);

// Checks the date isn't in the future
function notInFuture(control: AbstractControl): ValidationErrors | null {
  return control.value > today ? { future: true } : null;
}

// One form for adding and editing: opened with the patient's info to edit, or with no data to add.
@Component({
  imports: [ReactiveFormsModule, MatButtonModule, MatDialogModule, MatFormFieldModule, MatInputModule, MatSelectModule],
  templateUrl: './patient-form-dialog.html',
  styleUrl: './patient-form-dialog.scss',
})
export class PatientFormDialog {
  protected patient = inject<NewPatientPersonalInfo | null>(MAT_DIALOG_DATA);
  private dialogRef = inject(MatDialogRef<PatientFormDialog>);

  protected readonly sexes = Object.values(Sex);
  protected readonly healthPlans = Object.values(HealthPlan);
  protected readonly wards = Object.values(Ward);
  protected readonly sexLabels = SEX_LABELS;
  protected readonly healthPlanLabels = HEALTH_PLAN_LABELS;
  protected readonly wardLabels = WARD_LABELS;
  protected readonly today = today;

  protected form = inject(FormBuilder).group({
    firstName: [this.patient?.firstName ?? '', [Validators.required, notBlank, Validators.maxLength(50)]],
    lastName: [this.patient?.lastName ?? '', [Validators.required, notBlank, Validators.maxLength(50)]],
    nationalId: [this.patient?.nationalId ?? '', [Validators.required, Validators.pattern(/^\d{9}$/)]],
    sex: [this.patient?.sex ?? (null as Sex | null), Validators.required],
    birthDate: [this.patient?.birthDate ?? '', [Validators.required, notInFuture]],
    healthPlan: [this.patient?.healthPlan ?? (null as HealthPlan | null), Validators.required],
    ward: [this.patient?.ward ?? (null as Ward | null), Validators.required],
  });

  // Only shown when adding: after that, the diagnosis is changed by a doctor, not in this form.
  protected initialDiagnosis = inject(FormBuilder).control('', Validators.maxLength(500));

  // Adding: closes with the values every field. Editing: only the fields that differ from the patient's current info,
  // so the PATCH updates just those (nothing changed = closes like Cancel).
  protected savePatient(): void {
    const raw = this.form.getRawValue();
    const values = { ...raw, firstName: raw.firstName?.trim(), lastName: raw.lastName?.trim() };
    const patient = this.patient;
    if (!patient) {
      this.dialogRef.close({ ...values, diagnosis: this.initialDiagnosis.value?.trim() || null });
      return;
    }
    //turns the object into an array so we can filter and keep only the changed fields.
    const changes = Object.entries(values).filter(
      ([field, value]) => value !== patient[field as keyof NewPatientPersonalInfo],
    );
    this.dialogRef.close(changes.length ? Object.fromEntries(changes) : undefined);
  }

  // Removes anything that isn't a digit as it's typed or pasted, so the national ID stays numbers only.
  protected keepDigitsOnly(): void {
    const nationalId = this.form.controls.nationalId;
    nationalId.setValue(nationalId.value!.replace(/\D/g, ''));
  }
}
