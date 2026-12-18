import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { WardGroup } from '../models/patient';

@Injectable({ providedIn: 'root' })
export class PatientService {
  private http = inject(HttpClient);

  getPatientsByWard(): Observable<WardGroup[]> {
    return this.http.get<WardGroup[]>('/api/patients');
  }
}
