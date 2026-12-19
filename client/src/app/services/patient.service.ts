import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { PatientDetail, UpdateDiagnosis } from '../models/patient';
import { PatientActionResult } from '../models/patient-action-result';
import { WardGroup } from '../models/ward-group';

@Injectable({ providedIn: 'root' })
export class PatientService {
  private http = inject(HttpClient);

  // Last loaded list, kept while the app is open, so going back to the list shows it instantly.
  readonly wardGroups = signal<WardGroup[]>([]);

  getPatientsByWard(): Observable<WardGroup[]> {
    return this.http.get<WardGroup[]>('/api/patients').pipe(tap((groups) => this.wardGroups.set(groups)));
  }

  getPatient(id: number): Observable<PatientDetail> {
    return this.http.get<PatientDetail>(`/api/patients/${id}`);
  }

  changePatientDiagnosis(id: number, data: UpdateDiagnosis): Observable<PatientActionResult<UpdateDiagnosis>> {
    return this.http.patch<PatientActionResult<UpdateDiagnosis>>(`/api/patients/${id}/diagnosis`, data);
  }
}
