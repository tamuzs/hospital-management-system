import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { Medication, NewMedication } from '../models/medication';

@Injectable({ providedIn: 'root' })
export class MedicationService {
  private http = inject(HttpClient);

  prescribeMedication(patientId: number, medication: NewMedication): Observable<Medication> {
    return this.http.post<Medication>(`/api/patients/${patientId}/medications`, medication);
  }

  markMedicationGiven(patientId: number, medicationId: number): Observable<Medication> {
    return this.http.post<Medication>(`/api/patients/${patientId}/medications/${medicationId}/given`, {});
  }
}
