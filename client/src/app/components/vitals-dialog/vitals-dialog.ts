import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

// Form in a dialog: on Save it closes and returns the values to the page (the page sends them to the server).
@Component({
  imports: [ReactiveFormsModule, MatButtonModule, MatDialogModule, MatFormFieldModule, MatInputModule],
  templateUrl: './vitals-dialog.html',
  styleUrl: './vitals-dialog.scss',
})
export class VitalsDialog {
  protected form = inject(FormBuilder).group({
    heartRate: [null as number | null, [Validators.required, Validators.min(20), Validators.max(250)]],
    bpSystolic: [null as number | null, [Validators.required, Validators.min(50), Validators.max(250)]],
    bpDiastolic: [null as number | null, [Validators.required, Validators.min(30), Validators.max(150)]],
    temperature: [null as number | null, [Validators.required, Validators.min(30), Validators.max(45)]],
  });
}
