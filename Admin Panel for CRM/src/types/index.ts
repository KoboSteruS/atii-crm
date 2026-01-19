export type UserRole = 'admin' | 'manager' | 'lead';

export type CompanyStatus = 
  | 'new' 
  | 'in_progress' 
  | 'meeting' 
  | 'closed';

export type ActionType = 'call' | 'meeting' | 'note';

export type CallResult = 'answered' | 'no_answer' | 'busy' | 'wrong_number';
export type MeetingFormat = 'online' | 'offline';
export type ClosureResult = 'success' | 'fail';
export type DealResult = 'won' | 'lost' | null;

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  created_at: string;
}

export interface Company {
  id: string;
  name: string;
  industry?: string;
  source?: string;
  notes?: string;
  assigned_user_id: string | null;
  status: CompanyStatus;
  created_at: string;
  updated_at: string;
  
  // Контактная информация компании
  phone?: string;
  email?: string;
  website?: string;
  address?: string;
  
  // Контактное лицо (ЛПР)
  contact_person_name?: string;
  contact_person_position?: string;
  contact_person_phone?: string;
  contact_person_email?: string;
  
  // Цель работы
  purpose?: string;
}

export interface Contact {
  id: string;
  company_id: string;
  name: string;
  phone: string;
  email: string;
  position: string;
}

export interface Deal {
  id: string;
  company_id: string;
  expected_amount: number;
  actual_amount: number | null;
  currency: string;
  closed_at: string | null;
  result: DealResult;
}

export interface Action {
  id: string;
  company_id: string;
  user_id: string;
  action_type: ActionType;
  status_from: CompanyStatus | null;
  status_to: CompanyStatus | null;
  comment: string;
  data?: CallResultData | MeetingData | ClosureData | any;
  created_at: string;
}

export interface Task {
  id: string;
  company_id: string;
  user_id: string;
  task_type: string;
  description: string;
  due_at: string;
  completed_at: string | null;
}

export interface StatusConfig {
  name: CompanyStatus;
  label: string;
  order_index: number;
  requires_action: boolean;
  color: string;
}

export interface Meeting {
  id: string;
  company_id: string;
  user_id: string;
  scheduled_at: string;
  format: MeetingFormat;
  notes: string;
  created_at: string;
  completed: boolean;
}

export interface Closure {
  id: string;
  company_id: string;
  user_id: string;
  result: ClosureResult;
  reason: string;
  amount?: number;
  created_at: string;
}

export interface CallResultData {
  result: CallResult;
  duration?: number;
  notes: string;
}

export interface MeetingData {
  scheduled_at: string;
  format: MeetingFormat;
  notes: string;
}

export interface ClosureData {
  result: ClosureResult;
  reason: string;
  amount?: number;
}