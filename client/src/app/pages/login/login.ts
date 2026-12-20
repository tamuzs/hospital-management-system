import { Component, inject, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatSelectModule } from '@angular/material/select';
import { Router } from '@angular/router';

import { Staff } from '../../models/staff';
import { AuthService } from '../../services/auth.service';

@Component({
  imports: [MatButtonModule, MatCardModule, MatIconModule, MatSelectModule],
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class Login {
  private authService = inject(AuthService);
  private router = inject(Router);

  protected staffList = signal<Staff[]>([]);
  protected selectedUsername = signal('');
  protected error = signal('');

  constructor() {
    this.authService.getStaffList().subscribe({
      next: (staff) => this.staffList.set(staff),
      error: () => this.error.set('Could not load staff list.'),
    });
  }

  protected login(): void {
    this.error.set('');
    this.authService.login(this.selectedUsername()).subscribe({
      next: () => this.router.navigate(['/']),
      error: () => this.error.set('Login failed.'),
    });
  }
}
