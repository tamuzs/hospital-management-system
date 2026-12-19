import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { PatientDetail, NewPatientPersonalInfo, PatientListItem, UpdateDiagnosis, PatientPersonalInfo, UpdatePatientPersonalInfo } from '../models/patient';
import { PatientActionResult } from '../models/patient-action-result';
import { WardGroup } from '../models/ward-group';

@Injectable({ providedIn: 'root' })
export class PatientService {
  private http = inject(HttpClient);

  // Last loaded list, kept while the app is open, so going back to the list shows it instantly.
  readonly wardGroupedPatientList = signal<WardGroup[]>([]);

  getPatientsByWard(): Observable<WardGroup[]> {
    return this.http.get<WardGroup[]>('/api/patients').pipe(tap((groups) => this.wardGroupedPatientList.set(groups)));
  }

  getPatient(id: number): Observable<PatientDetail> {
    return this.http.get<PatientDetail>(`/api/patients/${id}`);
  }

  changePatientDiagnosis(id: number, data: UpdateDiagnosis): Observable<PatientActionResult<UpdateDiagnosis>> {
    return this.http.patch<PatientActionResult<UpdateDiagnosis>>(`/api/patients/${id}/diagnosis`, data);
  }

  addPatient(data: NewPatientPersonalInfo): Observable<PatientListItem> {
    return this.http.post<PatientListItem>('/api/patients', data).pipe(tap((patient) => this.addToPatientListState(patient)));
  }

  updatePatient(id: number, data: UpdatePatientPersonalInfo): Observable<PatientActionResult<PatientPersonalInfo>> {
    return this.http.patch<PatientActionResult<PatientPersonalInfo>>(`/api/patients/${id}`, data).pipe(
      tap(({ item }) => {
        const saved = this.wardGroupedPatientList().flatMap((group) => group.patients).find((patient) => patient.id === id);
        if (saved) {
          // The list refreshes anyway when you go back, but that takes 3s;
          // this avoids showing old data (or a deleted patient that leads to "Patient not found") meanwhile.
          // Remove + add (not update in place) also moves the row if the ward changed.
          this.removeFromPatientListState(id);
          this.addToPatientListState({ ...saved, firstName: item.firstName, lastName: item.lastName, ward: item.ward });
        }
      }),
    );
  }

  deletePatient(id: number): Observable<void> {
    return this.http.delete<void>(`/api/patients/${id}`).pipe(tap(() => this.removeFromPatientListState(id)));
  }

  // Add patients in the patient list instead reloading
  private addToPatientListState(patient: PatientListItem): void {
    this.wardGroupedPatientList.update((groups) =>
      groups.map((group) =>
        group.ward === patient.ward ? { ...group, patients: sortByName([...group.patients, patient]) } : group,
      ),
    );
  }

  private removeFromPatientListState(id: number): void {
    this.wardGroupedPatientList.update((groups) =>
      groups.map((group) => ({ ...group, patients: group.patients.filter((patient) => patient.id !== id) })),
    );
  }
}

// last name, then first name.
function sortByName(patients: PatientListItem[]): PatientListItem[] {
  return patients.sort((a, b) => a.lastName.localeCompare(b.lastName) || a.firstName.localeCompare(b.firstName));
}
