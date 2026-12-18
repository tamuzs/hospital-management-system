import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { NewVitals, Vitals } from '../models/vitals';

@Injectable({ providedIn: 'root' })
export class VitalsService {
  private http = inject(HttpClient);

  addVitals(patientId: number, vitals: NewVitals): Observable<Vitals> {
    return this.http.post<Vitals>(`/api/patients/${patientId}/vitals`, vitals);
  }
}
