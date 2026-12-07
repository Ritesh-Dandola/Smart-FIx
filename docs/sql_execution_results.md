# SQL Query Execution Results (Seeded Database)

## Q1: Retrieve all service requests along with employee names (top 5)
```json
[
  {
    "request_id": "SR150",
    "employee_name": "Siddharth Gupta",
    "asset_id": "NET2010",
    "title": "System crash BSOD",
    "priority": "Critical",
    "status": "Closed"
  },
  {
    "request_id": "SR149",
    "employee_name": "Meera Joshi",
    "asset_id": "PRI2009",
    "title": "Keyboard not working",
    "priority": "Medium",
    "status": "Closed"
  },
  {
    "request_id": "SR148",
    "employee_name": "Rohan Verma",
    "asset_id": "MON2008",
    "title": "VPN connection failure",
    "priority": "High",
    "status": "Closed"
  },
  {
    "request_id": "SR147",
    "employee_name": "Ananya Iyer",
    "asset_id": "DES2007",
    "title": "Software installation",
    "priority": "Low",
    "status": "Closed"
  },
  {
    "request_id": "SR146",
    "employee_name": "Vikram Singh",
    "asset_id": "LAP2006",
    "title": "Laptop overheating",
    "priority": "High",
    "status": "Closed"
  }
]
```

## Q2: Retrieve all open requests with High or Critical priority
```json
[
  {
    "request_id": "SR101",
    "employee_id": "EMP101",
    "title": "Laptop not starting",
    "priority": "High",
    "status": "Open"
  },
  {
    "request_id": "SR104",
    "employee_id": "EMP104",
    "title": "Network unavailable",
    "priority": "Critical",
    "status": "Open"
  },
  {
    "request_id": "SR106",
    "employee_id": "EMP106",
    "title": "Laptop overheating",
    "priority": "High",
    "status": "Open"
  },
  {
    "request_id": "SR108",
    "employee_id": "EMP108",
    "title": "VPN connection failure",
    "priority": "High",
    "status": "Open"
  },
  {
    "request_id": "SR110",
    "employee_id": "EMP110",
    "title": "System crash BSOD",
    "priority": "Critical",
    "status": "Open"
  },
  {
    "request_id": "SR111",
    "employee_id": "EMP111",
    "title": "Laptop not starting",
    "priority": "High",
    "status": "Open"
  }
]
```

## Q3: Display the number of requests assigned to each engineer
```json
[
  {
    "engineer_id": "ENG203",
    "total_assigned_requests": 8
  },
  {
    "engineer_id": "ENG204",
    "total_assigned_requests": 8
  },
  {
    "engineer_id": "ENG205",
    "total_assigned_requests": 8
  },
  {
    "engineer_id": "ENG201",
    "total_assigned_requests": 7
  },
  {
    "engineer_id": "ENG202",
    "total_assigned_requests": 7
  }
]
```

## Q4: Display the number of requests raised by each department
```json
[
  {
    "department": "Technical Support",
    "total_requests": 10
  },
  {
    "department": "Software Development",
    "total_requests": 10
  },
  {
    "department": "Human Resources",
    "total_requests": 10
  },
  {
    "department": "Finance",
    "total_requests": 10
  },
  {
    "department": "Administration",
    "total_requests": 10
  }
]
```

## Q5: Retrieve requests that have not been assigned to an engineer (top 5)
```json
[
  {
    "request_id": "SR101",
    "employee_id": "EMP101",
    "priority": "High",
    "status": "Open"
  },
  {
    "request_id": "SR102",
    "employee_id": "EMP102",
    "priority": "Medium",
    "status": "Open"
  },
  {
    "request_id": "SR103",
    "employee_id": "EMP103",
    "priority": "Low",
    "status": "Open"
  },
  {
    "request_id": "SR104",
    "employee_id": "EMP104",
    "priority": "Critical",
    "status": "Open"
  },
  {
    "request_id": "SR105",
    "employee_id": "EMP105",
    "priority": "Medium",
    "status": "Open"
  }
]
```

## Q6: Calculate the average resolution time of completed requests (hours)
```json
[
  {
    "avg_resolution_hours": 6.0
  }
]
```

## Q7: Display the total number of requests grouped by status
```json
[
  {
    "status": "Resolved",
    "total_requests": 15
  },
  {
    "status": "Open",
    "total_requests": 12
  },
  {
    "status": "In Progress",
    "total_requests": 10
  },
  {
    "status": "Assigned",
    "total_requests": 8
  },
  {
    "status": "Closed",
    "total_requests": 5
  }
]
```

## Q8: Retrieve employees who have raised more than one request (top 5)
```json
[
  {
    "employee_id": "EMP101",
    "name": "Rahul Sharma",
    "request_count": 3
  },
  {
    "employee_id": "EMP102",
    "name": "Priya Nair",
    "request_count": 3
  },
  {
    "employee_id": "EMP103",
    "name": "Arjun Mehta",
    "request_count": 3
  },
  {
    "employee_id": "EMP104",
    "name": "Sneha Patel",
    "request_count": 3
  },
  {
    "employee_id": "EMP105",
    "name": "Kiran Rao",
    "request_count": 3
  }
]
```

## Q9: Retrieve all comments associated with request SR113
```json
[
  {
    "comment_id": 1,
    "request_id": "SR113",
    "author_id": "ENG201",
    "author_role": "Engineer",
    "comment": "Initial diagnostics completed for SR113."
  }
]
```

## Q10: Update a request status within a transaction (verified & rolled back)
```json
{
  "request_id": "SR121",
  "status": "Resolved",
  "resolution_notes": "Verified via Q10 transaction"
}
```
