import { Ward } from '../enums/ward';

export interface PatientListItem {
  id: number;
  firstName: string;
  lastName: string;
  ward: Ward;
  diagnosis: string;
  lastVitalsAt: string | null;
}

export interface WardGroup {
  ward: Ward;
  patients: PatientListItem[];
}
