# SmartFix UI Wireframes

## 1. Employee Dashboard
```text
+-----------------------------------------------------------------------+
| [Wrench] SmartFix          [My Requests] [New Request] [Anil | Logout]|
+-----------------------------------------------------------------------+
| Welcome, Anil Kumar (EMP107 - Finance)                                |
|                                                                       |
| +---------------+  +---------------+  +---------------+               |
| | Total: 4      |  | Open: 2       |  | Resolved: 1   |               |
| +---------------+  +---------------+  +---------------+               |
|                                                                       |
| My Service Requests                        [+ Raise Service Request]  |
| Filter: [Status v] [Priority v]                                       |
| +--------+---------+--------------------+----------+--------+-------+ |
| | ID     | Asset   | Issue              | Priority | Status | View  | |
| +--------+---------+--------------------+----------+--------+-------+ |
| | SR106  | LAP2045 | Laptop overheating | High     | Open   | [Open]| |
| +--------+---------+--------------------+----------+--------+-------+ |
+-----------------------------------------------------------------------+
```

## 2. Support Engineer Dashboard
```text
+-----------------------------------------------------------------------+
| [Wrench] SmartFix    [Dashboard] [All Requests] [ENG201 | Logout]     |
+-----------------------------------------------------------------------+
| Support Engineer Dashboard                          (o) System Online |
|                                                                       |
| +------------+ +------------+ +------------+ +------------+ +-------+ |
| | Total: 50  | | Open: 12   | | Assigned:8 | | In Prog:10 | | Res:15| |
| +------------+ +------------+ +------------+ +------------+ +-------+ |
|                                                                       |
| [ Request Status Distribution Donut ]  | Production System Status     |
|   Open: 24% | Assigned: 16%            | Frontend App   [Operational] |
|   In Progress: 20% | Resolved: 30%     | Backend API    [Operational] |
|   Closed: 10%                          | PostgreSQL DB  [Operational] |
|                                                                       |
| Recent Service Requests       Filter: [Status v] [Priority v]         |
| +--------+----------+--------------------+----------+---------------+ |
| | ID     | Employee | Issue              | Priority | Status        | |
| +--------+----------+--------------------+----------+---------------+ |
| | SR101  | Rahul    | Laptop not starting| High     | Open          | |
| | SR102  | Priya    | Display flickering | Medium   | In Progress   | |
| +--------+----------+--------------------+----------+---------------+ |
+-----------------------------------------------------------------------+
```

## 3. Request Detail & Lifecycle View
```text
+-----------------------------------------------------------------------+
| <- Back to Requests                                                   |
| SR106: Laptop overheating                              [High] [Open]  |
| Asset: Laptop (LAP2045) | Raised by: Vikram (EMP106)                  |
+-----------------------------------------------------------------------+
| Lifecycle: (Open) ---> (Assigned) ---> (In Progress) ---> (Resolved)  |
|                                                                       |
| [Engineer Actions]                                                    |
| Assign Engineer: [ENG201 - Karthik v] [Assign]                        |
| Update Status:   [In Progress v]      [Update Status]                 |
| Resolution Notes: [__________________________________]                |
|                                                                       |
| Comments (2)                                                          |
| - ENG201: Cooling fan is not functioning properly. (2026-12-04 10:15) |
| - ENG201: Cooling fan replaced successfully.       (2026-12-04 11:30) |
| [Add a comment...                                  ] [Post Comment]   |
+-----------------------------------------------------------------------+
```
