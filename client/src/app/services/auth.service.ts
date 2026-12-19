import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { Role } from '../enums/role';
import { LoginResponse, Staff } from '../models/staff';
import { PatientService } from './patient.service';

const TOKEN_KEY = 'token';
const STAFF_KEY = 'staff';

// One shared instance for the whole app (providedIn: 'root'): holds the logged-in staff + token (localStorage).
@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private patientService = inject(PatientService);

  readonly currentStaff = signal<Staff | null>(JSON.parse(localStorage.getItem(STAFF_KEY) ?? 'null'));
  readonly isLoggedIn = computed(() => this.currentStaff() !== null);

  getStaffList(): Observable<Staff[]> {
    return this.http.get<Staff[]>('/api/staff');
  }

  login(username: string): Observable<LoginResponse> {
    // pipe chains operators on the response; tap saves the token on the side without changing the result.
    return this.http.post<LoginResponse>('/api/auth/login', { username }).pipe(
      tap((response) => {
        localStorage.setItem(TOKEN_KEY, response.token);
        localStorage.setItem(STAFF_KEY, JSON.stringify(response.staff));
        this.currentStaff.set(response.staff);
      }),
    );
  }

  logout(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(STAFF_KEY);
    this.currentStaff.set(null);
    this.patientService.wardGroupedPatientList.set([]);
  }

  getToken(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  }

  hasRole(...roles: Role[]): boolean {
    const staff = this.currentStaff();
    return staff !== null && roles.includes(staff.role);
  }
}
