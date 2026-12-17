-- =====================================================
-- F8'E 'DEH'1/ 'D(41J) H'D#,H1 'DE1C2J
-- Multi-Site Centralized HRMS & Payroll System
-- PostgreSQL Schema - Version 1.0
-- (F'!K 9DI 'DEH'5A'* 'DFG'&J) 'DE9*E/) - /J3E(1 2026
-- =====================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =====================================================
-- 1. 'DGJCD 'D*F8JEJ
-- =====================================================

CREATE TABLE sites (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(20) UNIQUE NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    name_en         VARCHAR(100),
    address         TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE factories (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_id         UUID NOT NULL REFERENCES sites(id),
    code            VARCHAR(20) NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    name_en         VARCHAR(100),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(site_id, code)
);

CREATE TABLE departments (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    factory_id      UUID NOT NULL REFERENCES factories(id),
    code            VARCHAR(20) NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    name_en         VARCHAR(100),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(factory_id, code)
);

CREATE TABLE sections (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    department_id   UUID NOT NULL REFERENCES departments(id),
    code            VARCHAR(20) NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    name_en         VARCHAR(100),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(department_id, code)
);

CREATE TABLE cost_centers (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(30) UNIQUE NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    site_id         UUID REFERENCES sites(id),
    is_active       BOOLEAN DEFAULT TRUE
);

-- =====================================================
-- 2. 'DE3*./EHF H'D5D'-J'*
-- =====================================================

CREATE TYPE user_role AS ENUM (
    'system_admin',
    'payroll_head',
    'hr_manager',
    'internal_auditor',
    'finance_manager',
    'ceo',
    'site_manager',
    'attendance_officer',
    'dept_manager'
);

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username        VARCHAR(50) UNIQUE NOT NULL,
    email           VARCHAR(150) UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    full_name       VARCHAR(150) NOT NULL,
    role            user_role NOT NULL,
    site_id         UUID REFERENCES sites(id),
    department_id   UUID REFERENCES departments(id),
    is_active       BOOLEAN DEFAULT TRUE,
    last_login      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 3. EDA 'DEH8A
-- =====================================================

CREATE TYPE gender_type AS ENUM ('male', 'female');
CREATE TYPE marital_status AS ENUM ('single', 'married', 'divorced', 'widowed');
CREATE TYPE employee_status AS ENUM (
    'active', 'probation', 'suspended', 'terminated', 'resigned', 'contract_ended'
);
CREATE TYPE contract_type AS ENUM (
    'permanent', 'fixed_term', 'seasonal', 'production'
);
CREATE TYPE wage_type AS ENUM ('monthly', 'daily', 'piece_rate');
CREATE TYPE payment_method AS ENUM ('bank', 'cash', 'check');

CREATE TABLE employees (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    emp_code                VARCHAR(20) UNIQUE NOT NULL,
    full_name_ar            VARCHAR(200) NOT NULL,
    full_name_en            VARCHAR(200),
    national_id             VARCHAR(14) UNIQUE,
    birth_date              DATE,
    gender                  gender_type,
    marital_status          marital_status,
    nationality             VARCHAR(50) DEFAULT 'E51J',
    religion                VARCHAR(50),
    photo_path              VARCHAR(500),
    phone_primary           VARCHAR(20),
    phone_secondary         VARCHAR(20),
    address_detailed        TEXT,
    governorate             VARCHAR(100),
    city                    VARCHAR(100),
    hire_date               DATE NOT NULL,
    work_start_date         DATE,
    contract_type           contract_type,
    status                  employee_status DEFAULT 'active',
    site_id                 UUID REFERENCES sites(id),
    factory_id              UUID REFERENCES factories(id),
    department_id           UUID REFERENCES departments(id),
    section_id              UUID REFERENCES sections(id),
    job_title               VARCHAR(150),
    job_grade               VARCHAR(50),
    direct_manager_id       UUID REFERENCES employees(id),
    higher_manager_id       UUID REFERENCES employees(id),
    cost_center_id          UUID REFERENCES cost_centers(id),
    work_nature             VARCHAR(100),
    work_system             VARCHAR(100),
    probation_end_date      DATE,
    contract_end_date       DATE,
    wage_type               wage_type DEFAULT 'monthly',
    basic_salary            DECIMAL(12,2) DEFAULT 0,
    job_salary              DECIMAL(12,2) DEFAULT 0,
    allowances              JSONB DEFAULT '{}',
    transport_allowance     DECIMAL(10,2) DEFAULT 0,
    meal_allowance          DECIMAL(10,2) DEFAULT 0,
    housing_allowance       DECIMAL(10,2) DEFAULT 0,
    total_salary            DECIMAL(12,2) DEFAULT 0,
    payment_method          payment_method DEFAULT 'bank',
    bank_account            VARCHAR(50),
    bank_name               VARCHAR(100),
    insurance_number        VARCHAR(50),
    insurance_start_date    DATE,
    insurance_salary        DECIMAL(12,2),
    insurance_office        VARCHAR(100),
    insurance_status        VARCHAR(50),
    fingerprint_id          VARCHAR(50),
    default_shift_id        UUID,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID REFERENCES users(id),
    updated_by              UUID REFERENCES users(id)
);

CREATE INDEX idx_employees_site ON employees(site_id);
CREATE INDEX idx_employees_status ON employees(status);
CREATE INDEX idx_employees_national_id ON employees(national_id);
CREATE INDEX idx_employees_emp_code ON employees(emp_code);

-- =====================================================
-- 4. E3*F/'* 'DEH8A
-- =====================================================

CREATE TYPE document_type AS ENUM (
    'national_id', 'birth_certificate', 'qualification',
    'experience_certificate', 'military_status', 'driving_license',
    'criminal_record', 'employment_contract',
    'form_1_insurance', 'form_6_end_of_service', 'other'
);

CREATE TABLE employee_documents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    doc_type        document_type NOT NULL,
    file_path       VARCHAR(500) NOT NULL,
    issue_date      DATE,
    expiry_date     DATE,
    status          VARCHAR(30) DEFAULT 'valid',
    notes           TEXT,
    uploaded_at     TIMESTAMPTZ DEFAULT NOW(),
    uploaded_by     UUID REFERENCES users(id)
);

-- =====================================================
-- 5. 'D9G/
-- =====================================================

CREATE TYPE asset_type AS ENUM (
    'phone_line', 'mobile', 'laptop', 'equipment', 'car', 'financial', 'other'
);

CREATE TABLE employee_assets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    asset_type      asset_type NOT NULL,
    description     TEXT,
    serial_number   VARCHAR(100),
    assigned_date   DATE NOT NULL,
    return_date     DATE,
    settlement_status VARCHAR(30) DEFAULT 'open',
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 6. 'DH1/J'* H'D-6H1
-- =====================================================

CREATE TYPE shift_type AS ENUM ('morning', 'evening', 'night', 'variable');

CREATE TABLE shifts (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(20) UNIQUE NOT NULL,
    name_ar         VARCHAR(100) NOT NULL,
    shift_type      shift_type NOT NULL,
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    work_hours      DECIMAL(4,2) NOT NULL,
    is_flexible     BOOLEAN DEFAULT FALSE,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE attendance_policies (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name_ar                 VARCHAR(100) NOT NULL,
    late_grace_minutes      INT DEFAULT 15,
    early_leave_grace       INT DEFAULT 10,
    overtime_start_after    INT DEFAULT 30,
    overtime_rate           DECIMAL(4,2) DEFAULT 1.5,
    hour_calculation_method VARCHAR(30) DEFAULT 'hour_for_hour',
    is_default              BOOLEAN DEFAULT FALSE,
    created_at              TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE attendance_raw (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID REFERENCES employees(id),
    fingerprint_id  VARCHAR(50),
    device_id       VARCHAR(50),
    site_id         UUID REFERENCES sites(id),
    punch_time      TIMESTAMPTZ NOT NULL,
    punch_type      VARCHAR(10),
    is_synced       BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_attendance_raw_emp_time ON attendance_raw(employee_id, punch_time);

CREATE TABLE attendance_daily (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    work_date       DATE NOT NULL,
    shift_id        UUID REFERENCES shifts(id),
    first_in        TIMESTAMPTZ,
    last_out        TIMESTAMPTZ,
    worked_hours    DECIMAL(5,2) DEFAULT 0,
    late_minutes    INT DEFAULT 0,
    early_leave_min INT DEFAULT 0,
    overtime_hours  DECIMAL(5,2) DEFAULT 0,
    status          VARCHAR(30) DEFAULT 'present',
    is_locked       BOOLEAN DEFAULT FALSE,
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(employee_id, work_date)
);

-- =====================================================
-- 7. 'D'3*+F'!'* H'D-1C'*
-- =====================================================

CREATE TYPE movement_type AS ENUM (
    'shift_change', 'hours_change', 'permission', 'mission',
    'leave', 'penalty', 'bonus', 'overtime_exception'
);

CREATE TABLE attendance_exceptions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    movement_type   movement_type NOT NULL,
    from_date       DATE NOT NULL,
    to_date         DATE NOT NULL,
    new_shift_id    UUID REFERENCES shifts(id),
    new_hours       DECIMAL(5,2),
    hour_value      DECIMAL(8,2),
    amount          DECIMAL(12,2),
    reason          TEXT,
    requires_approval BOOLEAN DEFAULT FALSE,
    approval_status VARCHAR(30) DEFAULT 'pending',
    approved_by_payroll UUID REFERENCES users(id),
    approved_by_hr      UUID REFERENCES users(id),
    approved_at         TIMESTAMPTZ,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_exceptions_emp_dates ON attendance_exceptions(employee_id, from_date, to_date);

-- =====================================================
-- 8. 'D%,'2'*
-- =====================================================

CREATE TYPE leave_type AS ENUM (
    'annual', 'casual', 'sick', 'unpaid', 'maternity', 'other'
);

CREATE TABLE leave_balances (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    year            INT NOT NULL,
    annual_balance  DECIMAL(5,2) DEFAULT 21,
    casual_balance  DECIMAL(5,2) DEFAULT 6,
    sick_balance    DECIMAL(5,2) DEFAULT 0,
    used_annual     DECIMAL(5,2) DEFAULT 0,
    used_casual     DECIMAL(5,2) DEFAULT 0,
    used_sick       DECIMAL(5,2) DEFAULT 0,
    UNIQUE(employee_id, year)
);

CREATE TABLE leave_requests (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    leave_type      leave_type NOT NULL,
    from_date       DATE NOT NULL,
    to_date         DATE NOT NULL,
    days_count      DECIMAL(5,2) NOT NULL,
    reason          TEXT,
    status          VARCHAR(30) DEFAULT 'pending',
    requested_by    UUID REFERENCES users(id),
    approved_by     UUID REFERENCES users(id),
    approved_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 9. 'D3DA H'D#B3'7
-- =====================================================

CREATE TABLE advances (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    amount          DECIMAL(12,2) NOT NULL,
    request_date    DATE NOT NULL,
    reason          TEXT,
    installments_count INT NOT NULL,
    installment_amount DECIMAL(12,2) NOT NULL,
    start_deduction_date DATE,
    remaining_amount DECIMAL(12,2) NOT NULL,
    status          VARCHAR(30) DEFAULT 'active',
    approved_by     UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE advance_installments (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    advance_id      UUID NOT NULL REFERENCES advances(id) ON DELETE CASCADE,
    due_date        DATE NOT NULL,
    amount          DECIMAL(12,2) NOT NULL,
    paid_amount     DECIMAL(12,2) DEFAULT 0,
    payroll_run_id  UUID,
    status          VARCHAR(30) DEFAULT 'pending',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 10. 'D9BH/
-- =====================================================

CREATE TABLE contracts (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    contract_type   contract_type NOT NULL,
    start_date      DATE NOT NULL,
    end_date        DATE,
    salary          DECIMAL(12,2),
    pdf_template_path VARCHAR(500),
    signed_pdf_path VARCHAR(500),
    status          VARCHAR(30) DEFAULT 'active',
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID REFERENCES users(id)
);

CREATE INDEX idx_contracts_end_date ON contracts(end_date) WHERE status = 'active';

-- =====================================================
-- 11. 'D1H'*( H'DE3J1'*
-- =====================================================

CREATE TYPE payroll_period_type AS ENUM ('weekly', 'monthly', 'production');

CREATE TABLE payroll_runs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_type     payroll_period_type NOT NULL,
    period_start    DATE NOT NULL,
    period_end      DATE NOT NULL,
    payment_date    DATE,
    site_id         UUID REFERENCES sites(id),
    status          VARCHAR(30) DEFAULT 'draft',
    total_gross     DECIMAL(15,2) DEFAULT 0,
    total_deductions DECIMAL(15,2) DEFAULT 0,
    total_net       DECIMAL(15,2) DEFAULT 0,
    employees_count INT DEFAULT 0,
    prepared_by         UUID REFERENCES users(id),
    prepared_at         TIMESTAMPTZ,
    hr_approved_by      UUID REFERENCES users(id),
    hr_approved_at      TIMESTAMPTZ,
    auditor_reviewed_by UUID REFERENCES users(id),
    auditor_reviewed_at TIMESTAMPTZ,
    finance_approved_by UUID REFERENCES users(id),
    finance_approved_at TIMESTAMPTZ,
    ceo_approved_by     UUID REFERENCES users(id),
    ceo_approved_at     TIMESTAMPTZ,
    official_pdf_path   VARCHAR(500),
    notes               TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE payroll_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    payroll_run_id  UUID NOT NULL REFERENCES payroll_runs(id) ON DELETE CASCADE,
    employee_id     UUID NOT NULL REFERENCES employees(id),
    basic_salary    DECIMAL(12,2) DEFAULT 0,
    job_salary      DECIMAL(12,2) DEFAULT 0,
    allowances      DECIMAL(12,2) DEFAULT 0,
    overtime        DECIMAL(12,2) DEFAULT 0,
    bonus           DECIMAL(12,2) DEFAULT 0,
    production_pay  DECIMAL(12,2) DEFAULT 0,
    other_earnings  DECIMAL(12,2) DEFAULT 0,
    gross_salary    DECIMAL(12,2) DEFAULT 0,
    tax             DECIMAL(12,2) DEFAULT 0,
    insurance_employee DECIMAL(12,2) DEFAULT 0,
    insurance_company  DECIMAL(12,2) DEFAULT 0,
    advance_deduction  DECIMAL(12,2) DEFAULT 0,
    penalty         DECIMAL(12,2) DEFAULT 0,
    absence_deduction DECIMAL(12,2) DEFAULT 0,
    late_deduction  DECIMAL(12,2) DEFAULT 0,
    other_deductions DECIMAL(12,2) DEFAULT 0,
    total_deductions DECIMAL(12,2) DEFAULT 0,
    net_salary      DECIMAL(12,2) DEFAULT 0,
    details         JSONB DEFAULT '{}',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_payroll_items_run ON payroll_items(payroll_run_id);
CREATE INDEX idx_payroll_items_emp ON payroll_items(employee_id);

-- =====================================================
-- 12. 'DEC'A"* H'D,2'!'*
-- =====================================================

CREATE TABLE bonuses_penalties (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    type            VARCHAR(20) NOT NULL,
    amount          DECIMAL(12,2) NOT NULL,
    reason          TEXT,
    effective_date  DATE NOT NULL,
    payroll_run_id  UUID REFERENCES payroll_runs(id),
    requires_approval BOOLEAN DEFAULT TRUE,
    approval_status VARCHAR(30) DEFAULT 'pending',
    approved_by_payroll UUID REFERENCES users(id),
    approved_by_hr  UUID REFERENCES users(id),
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 13. *BJJE 'D#/'!
-- =====================================================

CREATE TABLE performance_evaluations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id     UUID NOT NULL REFERENCES employees(id),
    evaluator_id    UUID NOT NULL REFERENCES users(id),
    year            INT NOT NULL,
    period          VARCHAR(20),
    score           DECIMAL(5,2),
    max_score       DECIMAL(5,2) DEFAULT 100,
    increase_percentage DECIMAL(5,2),
    comments        TEXT,
    status          VARCHAR(30) DEFAULT 'draft',
    secure_token    VARCHAR(100) UNIQUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    submitted_at    TIMESTAMPTZ
);

CREATE TABLE increase_rules (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scope_type      VARCHAR(30) NOT NULL,
    scope_id        UUID,
    min_score       DECIMAL(5,2),
    max_score       DECIMAL(5,2),
    increase_pct    DECIMAL(5,2) NOT NULL,
    year            INT NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 14. 'D61'&( H'D*#EJF'*
-- =====================================================

CREATE TABLE tax_brackets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    year            INT NOT NULL,
    from_amount     DECIMAL(12,2) NOT NULL,
    to_amount       DECIMAL(12,2),
    rate            DECIMAL(5,2) NOT NULL,
    fixed_amount    DECIMAL(12,2) DEFAULT 0,
    is_active       BOOLEAN DEFAULT TRUE
);

CREATE TABLE insurance_rates (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    year            INT NOT NULL,
    employee_share  DECIMAL(5,2) NOT NULL,
    company_share   DECIMAL(5,2) NOT NULL,
    effective_from  DATE NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE
);

-- =====================================================
-- 15. 3,D'* 'D1B'() (Audit)
-- =====================================================

CREATE TABLE audit_logs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id),
    action          VARCHAR(50) NOT NULL,
    entity_type     VARCHAR(50) NOT NULL,
    entity_id       UUID,
    employee_id     UUID REFERENCES employees(id),
    old_values      JSONB,
    new_values      JSONB,
    ip_address      VARCHAR(45),
    user_agent      TEXT,
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_employee ON audit_logs(employee_id);
CREATE INDEX idx_audit_user_date ON audit_logs(user_id, created_at);

-- =====================================================
-- 16. %9/'/'* 'DF8'E
-- =====================================================

CREATE TABLE system_settings (
    key             VARCHAR(100) PRIMARY KEY,
    value           JSONB NOT NULL,
    description     TEXT,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID REFERENCES users(id)
);

-- =====================================================
-- Views
-- =====================================================

CREATE OR REPLACE VIEW v_employee_full AS
SELECT
    e.*,
    s.name_ar AS site_name,
    f.name_ar AS factory_name,
    d.name_ar AS department_name,
    sec.name_ar AS section_name,
    dm.full_name_ar AS direct_manager_name
FROM employees e
LEFT JOIN sites s ON e.site_id = s.id
LEFT JOIN factories f ON e.factory_id = f.id
LEFT JOIN departments d ON e.department_id = d.id
LEFT JOIN sections sec ON e.section_id = sec.id
LEFT JOIN employees dm ON e.direct_manager_id = dm.id;

-- =====================================================
-- Seed Data
-- =====================================================

INSERT INTO shifts (code, name_ar, shift_type, start_time, end_time, work_hours) VALUES
('MORNING', 'H1/J) 5('-J)', 'morning', '08:00', '16:00', 8),
('EVENING', 'H1/J) E3'&J)', 'evening', '16:00', '00:00', 8),
('NIGHT',   'H1/J) DJDJ)',  'night',   '00:00', '08:00', 8),
('VARIABLE','H1/J) E*:J1)', 'variable','08:00', '16:00', 8);

INSERT INTO attendance_policies (name_ar, is_default) VALUES
(''D3J'3) 'D'A*1'6J)', TRUE);

COMMENT ON TABLE employees IS 'EDA 'DEH8A 'D4'ED -3( 'DEH'5A'* 'DE9*E/)';
COMMENT ON TABLE attendance_exceptions IS '4'4) 'D'3*+F'!'* H'D-1C'* 'DJHEJ)/'DA*1J)';
COMMENT ON TABLE payroll_runs IS 'E3J1'* 'D1H'*( E9 "DJ) 'D'9*E'/ 'D.E'3J)';
COMMENT ON TABLE audit_logs IS '*B'1J1 'D1B'() DE/J1 'DEH'1/ 'D(41J)';
