import { HealthPlan } from '../enums/health-plan';
import { Sex } from '../enums/sex';
import { Ward } from '../enums/ward';
import { Medication } from './medication';
import { TimelineEvent } from './timeline-event';
import { Vitals } from './vitals';

export interface PatientListItem {
  id: number;
  firstName: string;
  lastName: string;
  ward: Ward;
  diagnosis: string | null;
  lastVitalsAt: string | null;
}

export interface NewPatientPersonalInfo {
  nationalId: string;
  firstName: string;
  lastName: string;
  sex: Sex;
  birthDate: string;
  healthPlan: HealthPlan;
  ward: Ward;
}

// Sent when adding: the personal info plus what the patient was admitted with (null = not yet diagnosed).
export interface NewPatient extends NewPatientPersonalInfo {
  diagnosis: string | null;
}

// Sent when editing: only the fields the user changed (Partial = every field optional).
export type UpdatePatientPersonalInfo = Partial<NewPatientPersonalInfo>;

// Returned after from db, the saved info + the age, which changes if the birth date did.
export interface PatientPersonalInfo extends NewPatientPersonalInfo {
  age: number;
}

export interface PatientDetail extends PatientPersonalInfo {
  id: number;
  diagnosis: string | null;
  medications: Medication[];
  latestVitals: Vitals | null;
  timeline: TimelineEvent[];
}

export interface UpdateDiagnosis {
  diagnosis: string;
}
