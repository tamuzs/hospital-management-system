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
  diagnosis: string;
  lastVitalsAt: string | null;
}

export interface PatientDetail {
  id: number;
  nationalId: string;
  firstName: string;
  lastName: string;
  sex: Sex;
  birthDate: string;
  age: number;
  healthPlan: HealthPlan;
  ward: Ward;
  diagnosis: string;
  medications: Medication[];
  latestVitals: Vitals | null;
  timeline: TimelineEvent[];
}

export interface UpdateDiagnosis {
  diagnosis: string;
}
