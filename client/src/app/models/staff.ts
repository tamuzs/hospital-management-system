import { Role } from '../enums/role';

export interface Staff {
  id: number;
  username: string;
  role: Role;
}

export interface LoginResponse {
  token: string;
  staff: Staff;
}
