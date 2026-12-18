export enum Ward {
  ER = 'ER',
  INTERNAL_A = 'INTERNAL_A',
  INTERNAL_B = 'INTERNAL_B',
  ICU = 'ICU',
  SURGERY = 'SURGERY',
  PEDIATRICS = 'PEDIATRICS',
}

export const WARD_LABELS: Record<Ward, string> = {
  [Ward.ER]: 'Emergency (ER)',
  [Ward.INTERNAL_A]: 'Internal Medicine A',
  [Ward.INTERNAL_B]: 'Internal Medicine B',
  [Ward.ICU]: 'ICU',
  [Ward.SURGERY]: 'Surgery / Post-Op',
  [Ward.PEDIATRICS]: 'Pediatrics',
};
