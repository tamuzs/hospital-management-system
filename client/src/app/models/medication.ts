export interface NewMedication {
  name: string;
}

export interface Medication extends NewMedication {
  id: number;
  lastGivenAt: string | null;
}
