import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { notBlank } from '../../utils/validators';

@Component({
  imports: [ReactiveFormsModule, MatButtonModule, MatDialogModule, MatFormFieldModule, MatInputModule],
  templateUrl: './diagnosis-dialog.html',
  styles: 'mat-form-field { width: 100%; }',
})
export class DiagnosisDialog {
  protected form = inject(FormBuilder).nonNullable.group({
    diagnosis: ['', [Validators.required, notBlank, Validators.maxLength(500)]],
  });
}
