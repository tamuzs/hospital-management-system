import { HealthPlan } from '../enums/health-plan';
import { Sex } from '../enums/sex';
import { Ward } from '../enums/ward';
import { Medication } from './medication';
import { TimelineEvent } from './timeline-event';
import { Vitals } from './vitals';

// GET /patients: one row in the patient list.
export interface PatientListItem {
  id: number;
  nationalId: string;
  firstName: string;
  lastName: string;
  ward: Ward;
  diagnosis: string | null;
  lastVitalsAt: string | null;
}

// The fields the secretary fills in, in the add and edit form.
export interface PersonalInfo {
  nationalId: string;
  firstName: string;
  lastName: string;
  sex: Sex;
  birthDate: string;
  healthPlan: HealthPlan;
  ward: Ward;
}

// POST /patients: the personal info plus what the patient was admitted with (null = not yet diagnosed).
export interface NewPatient extends PersonalInfo {
  diagnosis: string | null;
}

// PATCH /patients/{id}: only the fields the user changed (Partial = every field optional).
export type PersonalInfoChanges = Partial<PersonalInfo>;

// PATCH /patients/{id} response: the saved info + the age, which changes if the birth date did.
export interface SavedPersonalInfo extends PersonalInfo {
  age: number;
}

// GET /patients/{id}: everything on the patient page.
export interface PatientDetail extends SavedPersonalInfo {
  id: number;
  diagnosis: string | null;
  medications: Medication[];
  latestVitals: Vitals | null;
  timeline: TimelineEvent[];
}

// PATCH /patients/{id}/diagnosis: the doctor's new diagnosis.
export interface DiagnosisChange {
  diagnosis: string;
}
