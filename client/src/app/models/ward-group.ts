import { Ward } from '../enums/ward';
import { PatientListItem } from './patient';

export interface WardGroup {
  ward: Ward;
  patients: PatientListItem[];
}
