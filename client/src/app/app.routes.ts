import { Routes } from '@angular/router';

import { PatientList } from './pages/patient-list/patient-list';

export const routes: Routes = [
  { path: '', component: PatientList },
  { path: '**', redirectTo: '' },
];
