# SecureCommerce Lab - HTTP Route Specification

Version: 1.0
Date: 2026-12-05
Status: Design baseline

## 1. Common Application Contract

Both application versions provide equivalent legitimate
business workflows using identical URL patterns and
HTTP methods.

Application endpoint:

    http://127.0.0.1:5000

Applications run sequentially during comparative tests.

GET requests must not modify business records.

Successful POST operations use HTTP 303 redirects.

## 2. Route Registry

| ID | Method | Path | Access |
|---|---|---|---|
| R01 | GET | / | Public |
| R02 | GET, POST | /login | Public |
| R03 | POST | /logout | Authenticated |
| R04 | GET | /products | Public |
| R05 | GET | /products/search | Public |
| R06 | GET | /products/<int:product_id> | Public |
| R07 | POST | /products/<int:product_id>/reviews | Authenticated |
| R08 | POST | /orders | Authenticated |
| R09 | GET | /orders | Authenticated |
| R10 | GET | /orders/<int:order_id> | Authenticated and owner |
| R11 | GET, POST | /account | Authenticated |
| R12 | GET | /shipping | Authenticated and owner |
| R13 | GET | /health | Local health check |

The registry contains 13 route entries, 12 distinct URL
patterns and 15 HTTP method-path combinations.

Access requirements represent intended secure behaviour.
Controlled experimental weaknesses are documented
separately.

## 3. Authentication Contract

Fields:

- username: required, 3-32 characters.
- password: required, bounded length.
- csrf_token: required where protection applies.

Responses:

- Valid credentials: 303.
- Invalid credentials: 401.
- Invalid input: 400.
- Rate limit exceeded: 429.

Both applications use the same password hashing policy.

Session signing keys and cookie names are independent.

Authentication errors must not disclose whether a
username exists.

## 4. Product Search Contract

Endpoint: GET /products/search

Query parameter: q

- Optional search text.
- Maximum length: 120 characters.
- Case-insensitive literal substring search.
- Empty query returns the catalogue.
- No matching products returns an empty result with 200.

Targeted vulnerability: V01 - SQL Injection.

## 5. Product Review Contract

Endpoint: POST /products/<int:product_id>/reviews

Fields:

- rating: integer from 1 to 5.
- content: 1-2000 characters.
- csrf_token: required where protection applies.

User identity is derived from the authenticated session.

The product must exist.

The server generates the creation timestamp.

Successful submission returns HTTP 303.

Targeted vulnerability: V02 - Stored XSS.

## 6. Order Placement Contract

Endpoint: POST /orders

Fields:

- product_id: existing product identifier.
- quantity: integer from 1 to 10.
- csrf_token: required where protection applies.

The server determines:

- User identity.
- Unit price.
- Total price.
- Order status.
- Creation timestamp.

Order and shipment creation use a single transaction.

Successful submission returns HTTP 303.

## 7. Order Access Contract

Endpoints:

- GET /orders
- GET /orders/<int:order_id>

Intended behaviour:

- Customers may list their own orders.
- Customers may access their own order details.
- Missing or unauthorised resources return HTTP 404.

Targeted vulnerability: V05 - IDOR.

## 8. Account Settings Contract

Endpoint: POST /account

Fields:

- email: required, valid format, maximum 254 characters.
- csrf_token: required where protection applies.

User identity is derived from the authenticated session.

Responses:

- Successful update: 303.
- Invalid input: 400.
- Duplicate email: 409.
- CSRF validation failure: 400.

Targeted vulnerability: V04 - CSRF.

## 9. Shipping Lookup Contract

Endpoint: GET /shipping

Query parameter: tracking_code

The lookup operates on synthetic shipping records only.

An omitted tracking code displays the lookup form.

Intended behaviour:

- Own shipment: 200.
- Missing or unauthorised shipment: 404.

No external shipping APIs are used.

Targeted vulnerability: V03 - OS Command Injection.

## 10. Health Check Contract

Endpoint: GET /health

Returns HTTP 200 when the application is ready.

Example response:

    {"status": "ok"}

The health check must not expose credentials, session
keys, filesystem paths or detailed configuration.

The health endpoint is excluded from business workflow
security and performance measurements.

## 11. Security Traceability

| Vulnerability | Routes | Primary Defense |
|---|---|---|
| V01 SQL Injection | R05 | Parameterised queries |
| V02 Stored XSS | R06, R07 | Output encoding |
| V03 OS Command Injection | R12 | Shell elimination |
| V04 CSRF | R11 | CSRF token validation |
| V05 IDOR | R10 | Object-level authorisation |
| V06 Brute-force | R02 | Rate limiting |

Secondary defenses and experimental configurations
will be defined in the Defense-in-Depth design.

## 12. Evaluation Requirements

The evaluation framework must verify actual security
outcomes rather than relying solely on HTTP status codes.

Relevant evidence includes:

- HTTP responses.
- Database state.
- Resource ownership.
- Browser behaviour.
- Application security events.
- Measured response latency.

Security controls must preserve legitimate functionality.

Independent runtime state and database reset procedures
must be maintained between experimental scenarios.

## 13. Safety Requirements

All application endpoints bind exclusively to loopback.

Vulnerable application experiments require Mode 03 and
verified dedicated runtime isolation.

Database reset and security ablation controls must not
be exposed through HTTP endpoints.

Only authorised local experiments and synthetic data
are permitted.

