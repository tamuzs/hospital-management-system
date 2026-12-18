export enum HealthPlan {
  CLALIT = 'clalit',
  MACCABI = 'maccabi',
  MEUHEDET = 'meuhedet',
  LEUMIT = 'leumit',
}

export const HEALTH_PLAN_LABELS: Record<HealthPlan, string> = {
  [HealthPlan.CLALIT]: 'Clalit',
  [HealthPlan.MACCABI]: 'Maccabi',
  [HealthPlan.MEUHEDET]: 'Meuhedet',
  [HealthPlan.LEUMIT]: 'Leumit',
};
