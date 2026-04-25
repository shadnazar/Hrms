# Celesta Glow CRM — Complete Development Roadmap

## Current Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## Role Hierarchy (Updated)

### Sales Chain
- Sales Manager → Assistant Sales Manager → Telecaller

### Field Sales Chain  
- District Manager → Assistant District Manager → Agent

### Media Chain
- Social Media Manager → Content Developer (videography + editing + design) → In-House Telecaller (influencer outreach)

### HR Chain
- HR Manager → Assistant HR

### Operations Chain
- Inventory Manager (order fulfillment, shipping, delivery tracking)

### Marketing Chain
- Digital Marketing Manager (campaigns, lead distribution)

### Finance
- Finance Manager

### Admin
- Full access to everything

---

## Commission Structure
- Agent: 10% per order
- Telecaller: 8% per order
- District Manager: 5% from agent orders + 1% from Asst DM total sales
- Assistant District Manager: 3% from assigned agent orders
- Sales Manager: 5% from telecaller orders + 1% from Asst SM total sales
- Assistant Sales Manager: 3% from assigned telecaller orders
- In-House Telecaller: 10% (influencer orders)
- Content Developer: Salary-based (no commission)

---

## PHASE 1 — New Roles & Commission Hierarchy
- [ ] Add roles: assistant_district_manager, assistant_sales_manager, inventory_manager, digital_marketing_manager
- [ ] Update ROLE_COLLECTIONS, AUTH_COLLECTIONS, seed data
- [ ] App.js routes + login routing for all new roles
- [ ] Commission chain: DM gets 5% + 1% from Asst DM; SM gets 5% + 1% from Asst SM
- [ ] One-click promotion: Agent → Asst DM, Telecaller → Asst SM
- [ ] Admin create user for all new roles with salary/incentive
- [ ] Update HR employee directory to show all roles

## PHASE 2 — Monthly Data Structure
- [ ] All dashboards: month/year filter pills (Jan-Dec + All)
- [ ] Month title header on every dashboard section
- [ ] Filter options: month/3months/6months/year
- [ ] Historical data permanently stored
- [ ] Orders, commissions, payroll, leads, expenses — all filterable by month

## PHASE 3 — District Manager Dashboard Overhaul
- [ ] Monthly projection based on previous month sales
- [ ] Asst DM creation + monitoring section
- [ ] Commission tab: agent name, agent commission, monthly dropdown history
- [ ] Monthly summary: total agents, agent earnings, DM earnings, Asst DM earnings, total payout
- [ ] Monitoring: orders, repeat orders, relation calls, payroll, rankings, team performance
- [ ] Agent ranking: latest orders, highest orders, better performance on top

## PHASE 4 — Assistant District Manager Dashboard
- [ ] Same features as DM but limited to assigned agents
- [ ] Can create orders like an agent
- [ ] Full commission + monitoring system
- [ ] Connected to admin/HR/finance employee sections

## PHASE 5 — Sales Manager Dashboard Overhaul
- [ ] Asst SM creation + monitoring section
- [ ] One-click TC → Asst SM promotion
- [ ] Telecaller monitoring with call stats
- [ ] Monthly projection from previous month
- [ ] Repeat order target tracking
- [ ] Relation calls with phone numbers

## PHASE 6 — Assistant Sales Manager Dashboard
- [ ] Same as SM but limited to assigned telecallers
- [ ] Can create own telecallers
- [ ] Connected to admin/HR/finance sections

## PHASE 7 — Inventory Manager Dashboard
- [ ] View new orders (day-wise with month filter)
- [ ] Order pipeline: New → Processing → Packed → Shipped → Delivered
- [ ] Mark shipped / mark delivered buttons
- [ ] Missing status alerts (not marked as shipped)
- [ ] Separate order views: from DM chain vs SM chain
- [ ] Total order count, conversion tracker
- [ ] Connected with admin order panel
- [ ] Commission triggers on delivery confirmation

## PHASE 8 — Repeat Orders & Relationship Calls (Enhanced)
- [ ] "Today's Calls" table: customer name, mobile, order date, product, staff, due date, status
- [ ] Auto-move to Today's Call when due date arrives
- [ ] Call button + Mark Ordered + Mark Completed
- [ ] 30-day repeat order cycle, 15-day relationship call
- [ ] Filters: Called / Not Called / All
- [ ] Warning cards on manager dashboards: Pending Calls, Called Today, Not Called, Repeat Due
- [ ] When called, remove from due section on manager dashboards
- [ ] Visible to: Agent/TC, SM, Asst SM, DM, Asst DM
- [ ] Test with sample data

## PHASE 9 — Telecaller Lead Entry Redesign
- [ ] Remove AI lead parser
- [ ] New lead form: Name, Mobile, Date, Source, Interested Products
- [ ] Product selection from master product list (multi-select checkboxes)
- [ ] First call auto-logged on lead creation
- [ ] Status dropdown: Interested, Not Interested, Follow-up Later, No Response, Busy, Order Created
- [ ] If Interested → instant "Create Order" button
- [ ] Flow: Lead Added → Notes → Status → Create Order

## PHASE 10 — Order Pipeline Board (Rapido Section)
- [ ] DM → Agents pipeline, SM → Telecallers pipeline
- [ ] Kanban-style: New → Processing → Packed → Shipped → Delivered → Repeat Due → Relationship Due
- [ ] Quick search, filter by team member, filter by status
- [ ] Follow-up alerts, conversion % tracker, order aging timer

## PHASE 11 — Instruction System (Enhanced)
- [ ] Admin creates role-specific instruction tabs
- [ ] Telecallers: first call handling, lead conversion script, follow-up methods
- [ ] Agents: close sale, upsell, customer handling
- [ ] Managers: team tracking, performance review, escalation
- [ ] Default permanent training: how to call, close sale, build trust, objection handling
- [ ] Role-based visibility

## PHASE 12 — Hiring Flow & Candidate Routing
- [ ] In-House TC logs candidates with: name, phone, role, status, location, experience
- [ ] Status: Contacted → Interested → Interviewed → Selected → Hired/Rejected
- [ ] When Selected: route to appropriate manager (Agent→DM, TC→SM, Content Dev→SMM, others→HR)
- [ ] DM gets "New Hiring" section, SM gets "Today Hire" section
- [ ] Candidate card: name, mobile, role, notes, call button (tel: link)
- [ ] Manager actions: Hire / Reject
- [ ] On Hire: auto-create employee account with role, payroll, commission, default password
- [ ] Default passwords: agent123, telecaller123, district123, etc.
- [ ] HR direct hiring also available
- [ ] Follow-up date/time for candidates

## PHASE 13 — HR Attendance & Leave System
- [ ] HR marks attendance (login/logout time) for each employee
- [ ] Hourly salary calculation from monthly salary
- [ ] If HR forgets, option to backfill attendance
- [ ] Employee leave request → HR approval
- [ ] Leave types: paid, unpaid, sick, casual
- [ ] Salary auto-calculated: attendance days × daily rate - unpaid leaves
- [ ] Leave records linked with payroll
- [ ] Employment terms: 9:30 AM - 6:00 PM, 30-min lunch, 30-day notice period

## PHASE 14 — HR Document Templates
- [ ] Welcome Letter, Offer Letter, Employment Letter, Agreement Letter
- [ ] Termination Letter, Warning Letter, Relieving Letter, Experience Certificate
- [ ] Auto-generate from employee details
- [ ] Company letterhead format
- [ ] Signature sections (company + employee)
- [ ] Send via email + download option
- [ ] Editable templates
- [ ] Company policies included

## PHASE 15 — Employee Task Sheet System
- [ ] Each employee: individual task dashboard
- [ ] Daily task assignment by department/role
- [ ] Employees add completed tasks manually
- [ ] HR/Admin view: day-wise, week-wise, month-wise
- [ ] Filters: date, week, month
- [ ] Auto-sync with selected date
- [ ] Examples: Content Dev output, SM targets, TC calls/conversions

## PHASE 16 — Influencer Outreach (Enhanced)
- [ ] Capture: name, followers, phone, email, platform, collaboration type
- [ ] Barter: enter product names → SM approval → Inventory Manager → product sending
- [ ] Paid: enter remuneration amount
- [ ] Interest status + follow-up date/time
- [ ] Direct product sending → auto create order → inventory section
- [ ] Contact details saved in company contact book

## PHASE 17 — Contact Management
- [ ] Company contact book with categories
- [ ] Categories: Influencers, Agents, Telecallers, Workers, Freelancers, Office Support
- [ ] Editable, searchable, regularly updated
- [ ] Accessible to relevant roles

## PHASE 18 — Digital Marketing Manager Dashboard
- [ ] Campaign management: name, manager, objective, budget, leads generated, purchases, conversions, status
- [ ] Lead distribution to departments (SM leads, DM leads, HR leads)
- [ ] Department access control (each sees only relevant data)
- [ ] Lead performance: total, assigned, converted, pending, rejected
- [ ] Daily/monthly reports: leads received, assigned, calls completed, conversions
- [ ] HR call log integration: lead source, campaign source, assigned dept

## PHASE 19 — Finance Enhancements
- [ ] Fund request from: DM, Asst DM, SM, Asst SM
- [ ] Fields: amount, purpose, date, approval status
- [ ] Auto-fetch commissions into payroll
- [ ] Monthly commission reports by category
- [ ] Multi-level commission structure editing in admin

## PHASE 20 — Performance & UI Polish
- [ ] Loading speed optimization (lazy loading, pagination)
- [ ] Mobile responsiveness across all dashboards
- [ ] Smooth navigation, minimal lag
- [ ] Clean UI, proper labels/headings
- [ ] Fix locality creation issues on DM portal
- [ ] Fix form layouts and save functionality
- [ ] Color alerts for pending work
- [ ] No unnecessary features, neatly arranged

---

## Existing Completed Features
- 11-role dashboards (Admin, SM, DM, TC, Agent, Finance, HR, SMM, In-House TC, Content Strategist, Content Developer)
- JWT auth, proxy login, universal tasks
- Commission engine (auto on delivery)
- Finance ledger (cash/bank), P&L system, monthly charts
- Payroll with salary/incentive/advance/bonus/deductions
- Content pillar → script → assign → production pipeline
- Influencer outreach + hiring tracker
- Repeat orders + relationship calls (basic)
- Role guidelines on all dashboards
- Click-to-call (tel: links)
- Hard reset (48hr delay, AMVPA2478F@123)
- SMTP email templates (welcome, increment, warning, termination)
- State → District → Locality → Agent flow with AI generation

## Credentials
- Admin: admin@celestaglow.com / admin123
- SM: salesmanager@celestaglow.com / sm123
- DM: manager1@celestaglow.com / mgr123
- TC: telecaller1-3@celestaglow.com / tc123
- Agent: agent1-3@celestaglow.com / agent123
- Finance: finance@celestaglow.com / fin123
- HR: hrmanager@celestaglow.com / hr123
- Social Media: socialmedia@celestaglow.com / social123
- In-House TC: inhouse1-2@celestaglow.com / ih123
- Content Strategist: contentstrat@celestaglow.com / cs123
- Content Developer: contentdev@celestaglow.com / cd123
