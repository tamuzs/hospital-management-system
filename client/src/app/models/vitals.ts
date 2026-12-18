export interface NewVitals {
  heartRate: number;
  bpSystolic: number;
  bpDiastolic: number;
  temperature: number;
}

export interface Vitals extends NewVitals {
  recordedAt: string;
}
