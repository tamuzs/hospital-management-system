import { Routes } from '@angular/router';

import { authGuard } from './guards/auth.guard';
import { Login } from './pages/login/login';
import { PatientDetailPage } from './pages/patient-detail/patient-detail';
import { PatientList } from './pages/patient-list/patient-list';

// URL -> page component; canActivate: [authGuard] blocks pages until logged in.
export const routes: Routes = [
  { path: 'login', component: Login },
  { path: '', component: PatientList, canActivate: [authGuard] },
  { path: 'patients/:id', component: PatientDetailPage, canActivate: [authGuard] },
  { path: '**', redirectTo: '' },
];
