export interface PersonalInformation {
  name?: string;
  email?: string;
  phone?: string;
  location?: string;
  linkedin?: string;
  github?: string;
  website?: string;
}

export interface WorkExperience {
  company?: string;
  title?: string;
  location?: string;
  start_date?: string;
  end_date?: string;
  description?: string[];
}

export interface Education {
  institution?: string;
  degree?: string;
  field?: string;
  start_date?: string;
  end_date?: string;
  gpa?: string;
  highlights?: string[];
}

export interface Project {
  name?: string;
  description?: string;
  technologies?: string[];
  url?: string;
  highlights?: string[];
}

export interface Certification {
  name?: string;
  issuer?: string;
  date?: string;
}

export interface ResumeData {
  personal_information?: PersonalInformation;
  summary?: string;
  skills?: Record<string, string[]>;
  work_experience?: WorkExperience[];
  education?: Education[];
  projects?: Project[];
  certifications?: Certification[];
  achievements?: string[];
}
