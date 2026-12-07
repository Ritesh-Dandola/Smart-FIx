-- SmartFix Required SQL Queries (Q1 - Q10)

-- Q1: Retrieve all service requests along with employee names
SELECT sr.request_id, e.name AS employee_name, sr.asset_id, sr.title, sr.priority, sr.status, sr.created_at
FROM service_requests sr
JOIN employees e ON sr.employee_id = e.employee_id
ORDER BY sr.created_at DESC;

-- Q2: Retrieve all open requests with High or Critical priority
SELECT request_id, employee_id, title, priority, status, created_at
FROM service_requests
WHERE status = 'Open' AND priority IN ('High', 'Critical')
ORDER BY created_at ASC;

-- Q3: Display the number of requests assigned to each engineer
SELECT engineer_id, COUNT(*) AS total_assigned_requests
FROM service_requests
WHERE engineer_id IS NOT NULL
GROUP BY engineer_id
ORDER BY total_assigned_requests DESC;

-- Q4: Display the number of requests raised by each department
SELECT e.department, COUNT(sr.request_id) AS total_requests
FROM employees e
LEFT JOIN service_requests sr ON e.employee_id = sr.employee_id
GROUP BY e.department
ORDER BY total_requests DESC;

-- Q5: Retrieve requests that have not been assigned to an engineer
SELECT request_id, employee_id, priority, status
FROM service_requests
WHERE engineer_id IS NULL;

-- Q6: Calculate the average resolution time of completed requests
SELECT AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600.0) AS avg_resolution_hours
FROM service_requests
WHERE status IN ('Resolved', 'Closed') AND resolved_at IS NOT NULL;

-- Q7: Display the total number of requests grouped by status
SELECT status, COUNT(*) AS total_requests
FROM service_requests
GROUP BY status
ORDER BY total_requests DESC;

-- Q8: Retrieve employees who have raised more than one request
SELECT e.employee_id, e.name, COUNT(sr.request_id) AS request_count
FROM employees e
JOIN service_requests sr ON e.employee_id = sr.employee_id
GROUP BY e.employee_id, e.name
HAVING COUNT(sr.request_id) > 1
ORDER BY request_count DESC;

-- Q9: Retrieve all comments associated with a particular request
SELECT comment_id, request_id, author_id, author_name, author_role, comment, created_at
FROM comments
WHERE request_id = 'SR106'
ORDER BY created_at ASC;

-- Q10: Update a request status and its resolution timestamp within a transaction
BEGIN;
UPDATE service_requests
SET status = 'Resolved',
    resolved_at = NOW(),
    resolution_notes = 'Cooling fan replaced and thermal paste reapplied.'
WHERE request_id = 'SR106' AND status = 'In Progress';
COMMIT;
