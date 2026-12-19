import { Component, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';

export interface ConfirmDialogData {
  message: string;
  confirmLabel: string;
}

// Reusable "are you sure?" dialog: closes with true on confirm, nothing on Cancel.
@Component({
  imports: [MatButtonModule, MatDialogModule],
  templateUrl: './confirm-dialog.html',
})
export class ConfirmDialog {
  // MAT_DIALOG_DATA = the data object passed in dialog.open(ConfirmDialog, { data: ... }), like props for generic confirm dialog
  protected data = inject<ConfirmDialogData>(MAT_DIALOG_DATA);
}
