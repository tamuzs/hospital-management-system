import { Validators } from '@angular/forms';

// Refuses text that is only spaces
export const notBlank = Validators.pattern(/\S/);
