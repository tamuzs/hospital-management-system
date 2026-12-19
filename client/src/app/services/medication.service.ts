import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { Medication, NewMedication } from '../models/medication';
import { PatientActionResult } from '../models/patient-action-result';

@Injectable({ providedIn: 'root' })
export class MedicationService {
  private http = inject(HttpClient);

  prescribeMedication(patientId: number, medication: NewMedication): Observable<PatientActionResult<Medication>> {
    return this.http.post<PatientActionResult<Medication>>(`/api/patients/${patientId}/medications`, medication);
  }

  markMedicationGiven(patientId: number, medicationId: number): Observable<PatientActionResult<Medication>> {
    return this.http.post<PatientActionResult<Medication>>(`/api/patients/${patientId}/medications/${medicationId}/given`, {});
  }
}
