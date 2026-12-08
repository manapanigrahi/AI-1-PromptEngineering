# Enterprise Test Case Generator for RetailHub
import os
import xlwt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

test_cases = [
    # =========================================================================
    # MODULE 1: AUTHENTICATION & AUTHORIZATION (TC_AUTH_001 to TC_AUTH_014)
    # =========================================================================
    {
        "tc_id": "TC_AUTH_001",
        "title": "Verify customer registration with valid email, mobile, password, and OTP verification",
        "preconditions": "RetailHub Auth Service running; email and mobile not previously registered.",
        "steps": "1. Send POST /api/v1/auth/register with valid email, mobile, and password.\n2. Intercept generated OTP from notification service.\n3. Send POST /api/v1/auth/verify-otp with email and OTP.",
        "test_data": 'email: "rajesh.kumar@example.com", mobile: "+919876543210", password: "Password@2026", otp: "654321"',
        "expected_result": "HTTP 201 Created. User record created in 'users' and 'customers' tables. Status set to ACTIVE. Password hashed with Argon2id. JWT issued.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_AUTH_002",
        "title": "Verify registration rejection with invalid or expired OTP",
        "preconditions": "Customer registration initiated; OTP generated with 5-minute expiry.",
        "steps": "1. Submit POST /api/v1/auth/verify-otp with incorrect OTP '000000'.\n2. Wait 5 minutes 1 second and submit original OTP.",
        "test_data": 'email: "rajesh.kumar@example.com", otp: "000000" / expired OTP',
        "expected_result": "HTTP 400 Bad Request / 422 Unprocessable Entity. Error code 'INVALID_OTP' / 'OTP_EXPIRED'. User status remains PENDING_VERIFICATION.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_AUTH_003",
        "title": "Verify registration rejection when email or mobile already exists in the system",
        "preconditions": "User with email 'rajesh.kumar@example.com' and mobile '+919876543210' already exists.",
        "steps": "1. Send POST /api/v1/auth/register with already registered email.\n2. Send POST /api/v1/auth/register with unique email but already registered mobile.",
        "test_data": 'email: "rajesh.kumar@example.com", mobile: "+919876543210"',
        "expected_result": "HTTP 409 Conflict. Error code 'EMAIL_ALREADY_EXISTS' or 'MOBILE_ALREADY_EXISTS'. No duplicate record created.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_AUTH_004",
        "title": "Verify password policy validation on registration (Length, uppercase, lowercase, number, special char)",
        "preconditions": "Auth service running.",
        "steps": "1. Attempt registration with password < 8 chars.\n2. Attempt with password lacking special characters.\n3. Attempt with password lacking digits.",
        "test_data": '1. "pass"\n2. "Password123"\n3. "Password@"',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'WEAK_PASSWORD' with specific message on missing complexity criteria.",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_AUTH_005",
        "title": "Verify customer login with valid credentials returns JWT access token and rotating refresh token",
        "preconditions": "Active registered customer exists in users table.",
        "steps": "1. Send POST /api/v1/auth/login with valid email and password.\n2. Inspect response payload, token claims, and expiry headers.",
        "test_data": 'email: "rajesh.kumar@example.com", password: "Password@2026"',
        "expected_result": "HTTP 200 OK. Returns accessToken (RS256 JWT, expiresIn: 900), refreshToken (7-day validity), role: 'CUSTOMER', failed_attempts reset to 0.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_AUTH_006",
        "title": "Verify login failure with incorrect password and increment of failed_attempts counter",
        "preconditions": "Active user exists with failed_attempts = 0.",
        "steps": "1. Send POST /api/v1/auth/login with correct email but wrong password.\n2. Query users table for failed_attempts count.",
        "test_data": 'email: "rajesh.kumar@example.com", password: "IncorrectPassword123"',
        "expected_result": "HTTP 401 Unauthorized. Error message 'Invalid email or password'. Database column failed_attempts incremented to 1.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_AUTH_007",
        "title": "Verify account lockout for exactly 15 minutes after 5 consecutive failed login attempts",
        "preconditions": "Active user exists with failed_attempts = 4.",
        "steps": "1. Perform 5th consecutive failed login attempt.\n2. Query users table locked_until timestamp.\n3. Immediately submit 6th attempt with correct credentials.",
        "test_data": 'email: "rajesh.kumar@example.com", password: "WrongPassword" (5th attempt), "Password@2026" (6th attempt)',
        "expected_result": "5th attempt increments counter to 5 and sets locked_until = now() + 15 mins. 6th attempt returns HTTP 423 Locked with error 'ACCOUNT_LOCKED'.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_AUTH_008",
        "title": "Verify account automatically unlocks exactly when 15-minute lockout period expires",
        "preconditions": "Account locked due to 5 failed attempts; locked_until timestamp set.",
        "steps": "1. Submit login at locked_until - 5 seconds.\n2. Wait until locked_until + 1 second.\n3. Submit login with correct password.",
        "test_data": 'email: "rajesh.kumar@example.com", password: "Password@2026"',
        "expected_result": "Step 1 returns HTTP 423 Locked. Step 3 returns HTTP 200 OK; login succeeds, failed_attempts reset to 0, locked_until cleared.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_AUTH_009",
        "title": "Verify successful login before 5 failed attempts resets failed_attempts counter to zero",
        "preconditions": "Active user has failed_attempts = 3.",
        "steps": "1. Send POST /api/v1/auth/login with valid password.\n2. Query users table failed_attempts column.",
        "test_data": 'email: "rajesh.kumar@example.com", password: "Password@2026"',
        "expected_result": "HTTP 200 OK. failed_attempts counter reset from 3 back to 0 in database.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_AUTH_010",
        "title": "Verify RBAC - Customer role blocked from executing Manager/Admin endpoints (403 Forbidden)",
        "preconditions": "Authenticated user with role 'CUSTOMER'; valid JWT access token.",
        "steps": "1. Send POST /api/v1/products (Admin/Manager endpoint) with customer token.\n2. Send PUT /api/v1/inventory/SKU-1/adjust with customer token.",
        "test_data": 'Authorization: Bearer <Customer_Token>, payload: {"sku": "NEW-01"}',
        "expected_result": "HTTP 403 Forbidden. Error code 'ACCESS_DENIED' with message 'User role does not have required permissions'.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_AUTH_011",
        "title": "Verify RBAC - Cashier role permitted to access POS billing but restricted from inventory adjustments",
        "preconditions": "Authenticated user with role 'CASHIER'.",
        "steps": "1. Cashier calls POST /api/v1/orders with channel: 'POS'.\n2. Cashier calls PUT /api/v1/inventory/SKU-1/adjust.",
        "test_data": 'Authorization: Bearer <Cashier_Token>',
        "expected_result": "Step 1 returns HTTP 201 Created (allowed). Step 2 returns HTTP 403 Forbidden (restricted to Manager/Admin).",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_AUTH_012",
        "title": "Verify refresh token rotation and immediate invalidation of old refresh token",
        "preconditions": "Customer logged in with valid refreshToken stored in DB.",
        "steps": "1. Send POST /api/v1/auth/refresh with valid refreshToken.\n2. Immediately resend same refreshToken in a second request.",
        "test_data": 'refreshToken: "<valid_initial_token>"',
        "expected_result": "Request 1 returns HTTP 200 OK with new accessToken and new rotated refreshToken. Request 2 returns HTTP 401 Unauthorized (old token blacklisted in Redis).",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_AUTH_013",
        "title": "Verify user logout blacklists refresh token in Redis cache",
        "preconditions": "Customer logged in with active refreshToken.",
        "steps": "1. Send POST /api/v1/auth/logout with refreshToken.\n2. Check Redis blacklist for token key.\n3. Attempt to use refreshToken to obtain new access token.",
        "test_data": 'refreshToken: "<token_to_revoke>"',
        "expected_result": "HTTP 204 No Content. Refresh token stored in Redis blacklist with remaining TTL. Step 3 returns HTTP 401 Unauthorized.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_AUTH_014",
        "title": "Verify forgot password flow invalidates existing active sessions across all devices",
        "preconditions": "Customer logged in on Web and Mobile app simultaneously.",
        "steps": "1. Request password reset via POST /api/v1/auth/forgot-password.\n2. Complete password reset via POST /api/v1/auth/reset-password.\n3. Send API call using previously issued JWT from Web/Mobile.",
        "test_data": 'email: "rajesh.kumar@example.com", newPassword: "UpdatedPassword#2026"',
        "expected_result": "Password hash updated. All prior access tokens and refresh tokens revoked; existing sessions return HTTP 401 Unauthorized.",
        "priority": "Med",
        "type": "Positive"
    },

    # =========================================================================
    # MODULE 2: CUSTOMER PROFILE & ADDRESS MANAGEMENT (TC_CUS_001 to TC_CUS_008)
    # =========================================================================
    {
        "tc_id": "TC_CUS_001",
        "title": "Verify customer can view own profile data but cannot view another customer's profile (BOLA/IDOR prevention)",
        "preconditions": "Customer A (id: 101) and Customer B (id: 102) logged in.",
        "steps": "1. Customer A calls GET /api/v1/customers/me.\n2. Customer A calls GET /api/v1/customers/102.",
        "test_data": 'Customer A token, Target ID: 102',
        "expected_result": "Step 1 returns HTTP 200 OK with Customer A details. Step 2 returns HTTP 403 Forbidden or 404 Not Found. IDOR attack prevented.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CUS_002",
        "title": "Verify customer can add multiple delivery addresses and switch default address",
        "preconditions": "Customer has 1 existing default address in addresses table.",
        "steps": "1. Send POST /api/v1/customers/me/addresses with new address and is_default: true.\n2. Query addresses table for customer.",
        "test_data": 'line1: "Flat 402, Green Heights", city: "Bengaluru", state: "Karnataka", pincode: "560001", is_default: true',
        "expected_result": "HTTP 201 Created. New address inserted. Previous default address has is_default flipped to false; exactly one default address maintained.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CUS_003",
        "title": "Verify address creation boundary validation for Indian 6-digit PIN code",
        "preconditions": "Customer logged in.",
        "steps": "1. Submit address with 5-digit PIN '56000'.\n2. Submit address with 7-digit PIN '5600011'.\n3. Submit address with non-numeric PIN '56000A'.\n4. Submit with valid 6-digit PIN '560001'.",
        "test_data": 'pincodes: "56000", "5600011", "56000A", "560001"',
        "expected_result": "Steps 1, 2, 3 return HTTP 422 Unprocessable Entity ('PIN code must be exactly 6 numeric digits'). Step 4 returns HTTP 201 Created.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CUS_004",
        "title": "Verify customer cannot delete an address currently linked to an active pending order",
        "preconditions": "Address ID 55 is linked to Order RH-2026-001 with status 'CREATED' / 'PAID'.",
        "steps": "1. Customer sends DELETE /api/v1/customers/me/addresses/55.\n2. Inspect response status code and DB integrity.",
        "test_data": 'addressId: 55',
        "expected_result": "HTTP 409 Conflict. Error code 'ADDRESS_IN_USE' with message 'Address cannot be deleted while linked to an active order'.",
        "priority": "Med",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CUS_005",
        "title": "Verify customer profile update sanitizes HTML/script tags to prevent stored XSS",
        "preconditions": "Customer logged in.",
        "steps": "1. Send PUT /api/v1/customers/me with name containing XSS payload.\n2. Retrieve profile via GET /api/v1/customers/me.",
        "test_data": 'name: "<script>alert(\'XSS\')</script> John Doe"',
        "expected_result": "HTTP 200 OK. Script tags stripped or HTML-entity encoded in database. XSS payload does not execute when rendered.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CUS_006",
        "title": "Verify DPDP Act 2023 compliance - Customer marketing consent withdrawal",
        "preconditions": "Customer has marketingConsent = true.",
        "steps": "1. Send PUT /api/v1/customers/me with marketingConsent: false.\n2. Check notification service audit logs.",
        "test_data": 'marketingConsent: false',
        "expected_result": "HTTP 200 OK. Consent preference updated. User excluded from promotional marketing campaigns per DPDP Act.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CUS_007",
        "title": "Verify DPDP Act 2023 compliance - Right to Erasure / Account deletion request",
        "preconditions": "Customer has completed past orders older than statutory tax retention period (8 years) and no active orders.",
        "steps": "1. Customer submits DELETE /api/v1/customers/me.\n2. Check users and customers tables.",
        "test_data": 'Customer ID: 105',
        "expected_result": "HTTP 200 OK. Personal data (email, mobile, address) anonymized/redacted. Account status marked DELETED.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CUS_008",
        "title": "Verify account deletion request is rejected when customer has active open orders",
        "preconditions": "Customer has an order in 'SHIPPED' status.",
        "steps": "1. Customer submits DELETE /api/v1/customers/me.\n2. Inspect response error.",
        "test_data": 'Customer ID: 106, Active Order: RH-2026-902',
        "expected_result": "HTTP 409 Conflict. Error code 'ACTIVE_ORDERS_EXIST'. Account deletion rejected until open orders are delivered or settled.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 3: PRODUCT CATALOG MANAGEMENT (TC_CAT_001 to TC_CAT_014)
    # =========================================================================
    {
        "tc_id": "TC_CAT_001",
        "title": "Verify product search with multi-parameter filters (Keyword, Category, Brand, Price range)",
        "preconditions": "Catalog contains active products across categories.",
        "steps": "1. Send GET /api/v1/products?q=cotton&category=10&brand=RetailStyle&minPrice=300&maxPrice=1200&page=1&size=20.\n2. Validate results.",
        "test_data": 'q="cotton", category=10, brand="RetailStyle", minPrice=300, maxPrice=1200, page=1, size=20',
        "expected_result": "HTTP 200 OK. Every item matches all query predicates. Response contains pagination metadata (page: 1, size: 20, total: N).",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CAT_002",
        "title": "Verify product catalog pagination boundary (First page, last page, and page beyond total records)",
        "preconditions": "Catalog has exactly 45 products; size = 20 (Total 3 pages: 20, 20, 5).",
        "steps": "1. Request page=1, size=20.\n2. Request page=3, size=20.\n3. Request page=4, size=20.",
        "test_data": '1. page=1, size=20\n2. page=3, size=20\n3. page=4, size=20',
        "expected_result": "Page 1 returns 20 items. Page 3 returns exactly 5 items. Page 4 returns HTTP 200 with items: [] and total: 45.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CAT_003",
        "title": "Verify pagination parameter validation for invalid page and size values",
        "preconditions": "Catalog service running.",
        "steps": "1. Send GET /api/v1/products?page=0.\n2. Send GET /api/v1/products?page=-1.\n3. Send GET /api/v1/products?size=500 (exceeding max allowed size 100).",
        "test_data": '1. page=0\n2. page=-1\n3. size=500',
        "expected_result": "HTTP 400 Bad Request / 422 Unprocessable Entity. Error messages: 'Page must be >= 1', 'Size cannot exceed maximum limit of 100'.",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CAT_004",
        "title": "Verify product price range filter boundary conditions (minPrice = maxPrice, 0 price, negative price)",
        "preconditions": "Products exist with exact price = 799.00 INR.",
        "steps": "1. GET /api/v1/products?minPrice=799&maxPrice=799.\n2. GET /api/v1/products?minPrice=-50.\n3. GET /api/v1/products?minPrice=1000&maxPrice=500 (min > max).",
        "test_data": '1. min=799, max=799\n2. min=-50\n3. min=1000, max=500',
        "expected_result": "1. Returns HTTP 200 with only items priced at 799.00.\n2. Returns HTTP 422 ('Price cannot be negative').\n3. Returns HTTP 422 ('minPrice cannot exceed maxPrice').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CAT_005",
        "title": "Verify Admin/Store Manager can create product with all mandatory attributes and GST tax rate",
        "preconditions": "Admin authenticated with JWT.",
        "steps": "1. Send POST /api/v1/products with SKU, name, description, categoryId, brand, price, taxRate: 18.0, images.\n2. Query products table.",
        "test_data": 'sku: "POLO-BLK-M", name: "Men Black Polo T-Shirt", price: 899.00, taxRate: 18.0, categoryId: 12',
        "expected_result": "HTTP 201 Created. Product created with unique ID; status set to ACTIVE; audit log created with user ID.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CAT_006",
        "title": "Verify product creation rejection when SKU format is invalid or duplicate",
        "preconditions": "Product with SKU 'POLO-BLK-M' already exists in products table.",
        "steps": "1. Submit POST /api/v1/products with duplicate SKU 'POLO-BLK-M'.\n2. Submit POST /api/v1/products with SKU containing spaces or illegal characters.",
        "test_data": '1. sku: "POLO-BLK-M"\n2. sku: "INVALID SKU!@#"',
        "expected_result": "Step 1 returns HTTP 409 Conflict ('Product SKU already exists'). Step 2 returns HTTP 422 ('SKU contains invalid characters').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CAT_007",
        "title": "Verify product taxRate validation against allowed Indian GST slabs (0%, 5%, 12%, 18%, 28%)",
        "preconditions": "Admin authenticated.",
        "steps": "1. Attempt product creation with taxRate = 18.0 (allowed).\n2. Attempt product creation with taxRate = 13.5 (unsupported slab).\n3. Attempt with taxRate = -5.0.",
        "test_data": 'taxRates: 18.0, 13.5, -5.0',
        "expected_result": "Step 1 returns HTTP 201 Created. Steps 2 and 3 return HTTP 422 Unprocessable Entity ('taxRate must be a valid GST slab: 0, 5, 12, 18, 28').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CAT_008",
        "title": "Verify soft deactivation of product hides item from customer search but preserves historical orders",
        "preconditions": "Product ID 205 exists with multiple historical customer orders.",
        "steps": "1. Admin sends DELETE /api/v1/products/205.\n2. Customer performs search for Product 205.\n3. Customer views past order containing Product 205.",
        "test_data": 'productId: 205',
        "expected_result": "HTTP 200/204. Product status updated to INACTIVE in DB. Customer search excludes product. Past order displays product name, SKU, and purchased price without error.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CAT_009",
        "title": "Verify updating product details updates Redis cache and invalidates stale catalog cache",
        "preconditions": "Product 101 cached in Redis (GET /api/v1/products/101 executed).",
        "steps": "1. Admin sends PUT /api/v1/products/101 with updated price: 999.00.\n2. Send GET /api/v1/products/101 immediately.",
        "test_data": 'productId: 101, newPrice: 999.00',
        "expected_result": "HTTP 200 OK. Database updated. Redis cache key for product 101 evicted/refreshed. GET returns updated price 999.00.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CAT_010",
        "title": "Verify hierarchical category management and retrieval of subcategories",
        "preconditions": "Parent category 'Apparel' (ID: 1) exists.",
        "steps": "1. Admin creates subcategory 'Men Footwear' with parent_id: 1.\n2. Customer calls GET /api/v1/categories?parentId=1.",
        "test_data": 'name: "Men Footwear", parent_id: 1',
        "expected_result": "HTTP 201 Created. Subcategory linked to parent. GET returns tree structure showing 'Men Footwear' nested under 'Apparel'.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CAT_011",
        "title": "Verify prevention of circular category references in category hierarchy",
        "preconditions": "Category A (ID: 10) is parent of Category B (ID: 11).",
        "steps": "1. Admin attempts to update Category A setting its parent_id to 11.\n2. Inspect response.",
        "test_data": 'categoryId: 10, parent_id: 11',
        "expected_result": "HTTP 409 Conflict / 422 Unprocessable Entity. Error code 'CIRCULAR_CATEGORY_DEPENDENCY'. Update blocked.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CAT_012",
        "title": "Verify category deletion is blocked when active products are mapped to the category",
        "preconditions": "Category ID 15 has 8 active products mapped to it.",
        "steps": "1. Admin sends DELETE /api/v1/categories/15.\n2. Observe response error.",
        "test_data": 'categoryId: 15',
        "expected_result": "HTTP 409 Conflict. Error code 'CATEGORY_HAS_PRODUCTS' ('Cannot delete category with associated active products').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_CAT_013",
        "title": "Verify bulk product import via CSV with valid and malformed rows (Partial success reporting)",
        "preconditions": "Admin authenticated; CSV file prepared with 20 valid rows and 3 error rows (1 duplicate SKU, 1 invalid tax rate, 1 negative price).",
        "steps": "1. Upload CSV to POST /api/v1/products/bulk-import.\n2. Inspect response status code and error breakdown.",
        "test_data": 'File: products_bulk.csv (23 rows)',
        "expected_result": "HTTP 207 Multi-Status. 20 valid rows committed to DB. 3 error rows returned with specific line numbers and error reasons.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CAT_014",
        "title": "Verify bulk product import rejects non-CSV file uploads (e.g. .exe, .sh, .pdf)",
        "preconditions": "Admin authenticated.",
        "steps": "1. Attempt to upload a PDF or executable file renamed as .csv to /bulk-import.\n2. Inspect MIME validation.",
        "test_data": 'File: malicious_script.exe',
        "expected_result": "HTTP 415 Unsupported Media Type / 422 Unprocessable Entity ('Only valid CSV files with text/csv MIME type allowed').",
        "priority": "High",
        "type": "Negative"
    },

    # =========================================================================
    # MODULE 4: INVENTORY MANAGEMENT & STOCK MOVEMENTS (TC_INV_001 to TC_INV_012)
    # =========================================================================
    {
        "tc_id": "TC_INV_001",
        "title": "Verify multi-store stock segregation for the same SKU",
        "preconditions": "SKU 'JEANS-01' stocked in Store A (ST-01, qty: 50) and Store B (ST-02, qty: 20).",
        "steps": "1. Send GET /api/v1/inventory/JEANS-01?storeId=ST-01.\n2. Send GET /api/v1/inventory/JEANS-01?storeId=ST-02.",
        "test_data": 'SKU: "JEANS-01", storeIds: "ST-01", "ST-02"',
        "expected_result": "Store A returns quantity 50; Store B returns quantity 20. Stock balances are strictly segregated per store.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_INV_002",
        "title": "Verify stock reservation lifecycle (Available -> Reserved on order -> Committed on payment)",
        "preconditions": "SKU 'WATCH-01' has quantity = 10, reserved_qty = 0 (available = 10).",
        "steps": "1. Customer places order for 2 units.\n2. Query inventory table reserved_qty.\n3. Gateway sends successful payment webhook.\n4. Query inventory table quantity and reserved_qty.",
        "test_data": 'SKU: "WATCH-01", orderQty: 2',
        "expected_result": "After Step 1: reserved_qty = 2, available = 8. After Step 3: quantity decrements from 10 to 8, reserved_qty decrements to 0.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_INV_003",
        "title": "Verify boundary stock reservation when order quantity equals exact available stock (Stock drops to 0)",
        "preconditions": "SKU 'BAG-01' has available stock = 1 unit.",
        "steps": "1. Customer A places order for 1 unit.\n2. Check inventory table available_qty.\n3. Customer B attempts to add BAG-01 to cart.",
        "test_data": 'SKU: "BAG-01", availableQty: 1, orderQty: 1',
        "expected_result": "Order placed successfully. available_qty becomes 0. Storefront updates inStock flag to false. Customer B receives 'Item Out of Stock'.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_INV_004",
        "title": "Verify rejection of order creation when requested quantity exceeds available stock by 1 unit",
        "preconditions": "SKU 'HEADPH-01' has quantity = 5, reserved_qty = 1 (available = 4).",
        "steps": "1. Customer submits order requesting 5 units of 'HEADPH-01'.\n2. Inspect response error.",
        "test_data": 'SKU: "HEADPH-01", requestedQty: 5, available: 4',
        "expected_result": "HTTP 409 Conflict. Error code 'INSUFFICIENT_STOCK' ('Requested 5 units but only 4 units available'). No reservation made.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_INV_005",
        "title": "Verify automatic stock reservation release when unpaid order exceeds 15-minute timeout",
        "preconditions": "Order RH-2026-880 created 15 minutes ago with 3 units of SKU 'SHIRT-01' reserved; unpaid.",
        "steps": "1. Scheduled timeout cron job triggers at minute 16.\n2. Verify order status.\n3. Verify inventory table reserved_qty.",
        "test_data": 'orderId: "RH-2026-880", reservedQty: 3, timeout: 15 minutes',
        "expected_result": "Cron marks order CANCELLED. Publishes 'OrderCancelled'. Inventory Service releases reservation: reserved_qty decrements by 3; available_qty restored.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_INV_006",
        "title": "Verify low-stock alert triggered when stock drops to or below reorder_level",
        "preconditions": "SKU 'SHOES-01' has reorder_level = 5, quantity = 6, reserved_qty = 0.",
        "steps": "1. Order for 1 unit is paid (quantity becomes 5 = reorder_level).\n2. Check event bus for 'StockLow' event.\n3. Call GET /api/v1/inventory/low-stock.",
        "test_data": 'SKU: "SHOES-01", reorderLevel: 5, newQuantity: 5',
        "expected_result": "Domain event 'StockLow' published. SKU appears in GET /api/v1/inventory/low-stock list. Alert email sent to Store Manager.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_INV_007",
        "title": "Verify manual stock adjustment requires valid reason code and updates stock_movements audit trail",
        "preconditions": "Store Manager authenticated; SKU 'SHOES-01' has quantity = 25.",
        "steps": "1. Send PUT /api/v1/inventory/SHOES-01/adjust with delta: -3, reason: 'DAMAGED_IN_STORE'.\n2. Query stock_movements and audit_logs tables.",
        "test_data": 'delta: -3, reason: "DAMAGED_IN_STORE", storeId: "ST-01"',
        "expected_result": "HTTP 200 OK. Stock updated to 22. Record appended to 'stock_movements' with delta, reason, manager user_id, timestamp. Audit log created.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_INV_008",
        "title": "Verify manual stock adjustment rejection when mandatory reason code is omitted",
        "preconditions": "Store Manager authenticated.",
        "steps": "1. Send PUT /api/v1/inventory/SHOES-01/adjust with delta: -5 and empty reason.\n2. Inspect response.",
        "test_data": 'delta: -5, reason: ""',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'REASON_REQUIRED' ('Adjustment reason code must be specified'). Stock unchanged.",
        "priority": "Med",
        "type": "Negative"
    },
    {
        "tc_id": "TC_INV_009",
        "title": "Verify manual stock adjustment rejection when negative delta exceeds current available stock",
        "preconditions": "SKU 'SHOES-01' has quantity = 4.",
        "steps": "1. Manager attempts adjustment with delta: -10 (which would cause negative stock -6).\n2. Inspect response.",
        "test_data": 'currentQty: 4, delta: -10',
        "expected_result": "HTTP 409 Conflict / 422 Unprocessable Entity. Error 'NEGATIVE_STOCK_DISALLOWED' ('Cannot reduce stock below 0').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_INV_010",
        "title": "Verify inter-store stock transfer creates transfer order, decrements source, and increments destination",
        "preconditions": "Store ST-01 has 50 units of SKU 'JACKET-01'; Store ST-02 has 5 units.",
        "steps": "1. Initiate stock transfer of 10 units from ST-01 to ST-02.\n2. Mark transfer as 'DISPATCHED'.\n3. Mark transfer as 'RECEIVED' at ST-02.",
        "test_data": 'sku: "JACKET-01", fromStore: "ST-01", toStore: "ST-02", qty: 10',
        "expected_result": "On dispatch: ST-01 stock becomes 40, in_transit = 10. On receipt: ST-02 stock becomes 15, in_transit = 0. Audit trail records transfer ID.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_INV_011",
        "title": "Verify inter-store stock transfer rollback when transfer is aborted in transit",
        "preconditions": "Transfer of 10 units in transit from ST-01 to ST-02.",
        "steps": "1. Store Manager cancels transfer with reason 'VEHICLE_BREAKDOWN_RETURN_TO_SOURCE'.\n2. Query inventory at ST-01.",
        "test_data": 'transferId: "TRF-9001"',
        "expected_result": "Transfer marked CANCELLED. In-transit qty cleared; 10 units restored to source store ST-01 (stock back to 50).",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_INV_012",
        "title": "Verify high concurrency stock reservation race condition (Database row locking / SELECT FOR UPDATE)",
        "preconditions": "SKU 'LIMITED-EDITION' has exactly 1 unit in stock across all stores.",
        "steps": "1. Simulate 20 concurrent threads attempting to place orders for this 1 unit at the exact same millisecond.\n2. Verify inventory state.",
        "test_data": '20 concurrent checkout requests for SKU "LIMITED-EDITION", qty: 1',
        "expected_result": "Exactly 1 request succeeds with HTTP 201 Created and reserves the unit. 19 requests return HTTP 409 Conflict ('INSUFFICIENT_STOCK'). Stock never drops below 0.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 5: SHOPPING CART MANAGEMENT (TC_CRT_001 to TC_CRT_012)
    # =========================================================================
    {
        "tc_id": "TC_CRT_001",
        "title": "Verify adding in-stock product to cart and verifying cart item attributes",
        "preconditions": "Customer logged in; cart empty; SKU 'TSHIRT-01' price = 499.00.",
        "steps": "1. Send POST /api/v1/cart/items with sku: 'TSHIRT-01', qty: 2.\n2. Inspect response payload.",
        "test_data": 'sku: "TSHIRT-01", qty: 2',
        "expected_result": "HTTP 201 Created. Cart item added with itemId, sku, qty: 2, unitPrice: 499.00, subtotal: 998.00.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_002",
        "title": "Verify adding same product multiple times increments item quantity rather than duplicating row",
        "preconditions": "Cart already contains SKU 'TSHIRT-01' with qty = 2.",
        "steps": "1. Send POST /api/v1/cart/items with sku: 'TSHIRT-01', qty: 3.\n2. Call GET /api/v1/cart.",
        "test_data": 'sku: "TSHIRT-01", qty: 3',
        "expected_result": "HTTP 200 OK. Cart contains exactly 1 row for 'TSHIRT-01' with updated qty = 5 and subtotal = 2495.00.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_003",
        "title": "Verify cart item quantity update and automatic recalculation of subtotal and tax",
        "preconditions": "Cart item ID 25 has qty = 5.",
        "steps": "1. Send PUT /api/v1/cart/items/25 with qty: 2.\n2. Inspect response totals.",
        "test_data": 'itemId: 25, qty: 2',
        "expected_result": "HTTP 200 OK. Item qty updated to 2. Subtotal, tax breakup, and grand total recalculated immediately.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_004",
        "title": "Verify setting cart item quantity to 0 removes the item from the cart",
        "preconditions": "Cart contains item ID 25.",
        "steps": "1. Send PUT /api/v1/cart/items/25 with qty: 0.\n2. Call GET /api/v1/cart.",
        "test_data": 'itemId: 25, qty: 0',
        "expected_result": "HTTP 200 OK. Item 25 deleted from cart_items table. GET /api/v1/cart does not contain item 25.",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CRT_005",
        "title": "Verify cart item update rejection for negative quantities",
        "preconditions": "Cart contains item ID 25.",
        "steps": "1. Send PUT /api/v1/cart/items/25 with qty: -1.\n2. Send PUT /api/v1/cart/items/25 with non-integer qty: 2.5.",
        "test_data": '1. qty: -1\n2. qty: 2.5',
        "expected_result": "HTTP 400 Bad Request / 422 Unprocessable Entity ('Quantity must be a positive integer'). Cart unchanged.",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CRT_006",
        "title": "Verify maximum quantity limit per product in cart (e.g. max 10 units per order)",
        "preconditions": "Business rule restricts max 10 units per SKU per retail customer.",
        "steps": "1. Attempt to add qty: 11 of SKU 'TSHIRT-01' to cart.\n2. Attempt with qty: 10.",
        "test_data": '1. qty: 11\n2. qty: 10',
        "expected_result": "Step 1 returns HTTP 422 Unprocessable Entity ('Maximum order limit of 10 units reached for this item'). Step 2 returns HTTP 201 Created.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CRT_007",
        "title": "Verify explicit removal of an item from cart via DELETE /api/v1/cart/items/{itemId}",
        "preconditions": "Cart contains 2 items (Item A, Item B).",
        "steps": "1. Send DELETE /api/v1/cart/items/{itemA_id}.\n2. Retrieve cart via GET /api/v1/cart.",
        "test_data": 'itemId: itemA_id',
        "expected_result": "HTTP 200/204 No Content. Item A removed; Item B remains in cart; cart totals adjusted.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_008",
        "title": "Verify cart stock validation warning when in-cart item quantity exceeds current inventory",
        "preconditions": "Customer has 5 units of 'CAP-01' in cart. While user is browsing, another order reduces available stock to 2.",
        "steps": "1. Customer opens cart (GET /api/v1/cart).\n2. Inspect response warnings.",
        "test_data": 'SKU: "CAP-01", cartQty: 5, currentStock: 2',
        "expected_result": "HTTP 200 OK. Response flags item with 'INSUFFICIENT_STOCK_WARNING': 'Only 2 units currently available'. Checkout button disabled until adjusted.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_CRT_009",
        "title": "Verify price change synchronization in cart when admin updates product catalog price",
        "preconditions": "Item in cart was added at 499.00 INR. Admin updates price to 599.00 INR.",
        "steps": "1. Customer retrieves cart via GET /api/v1/cart.\n2. Observe cart item unit_price and subtotal.",
        "test_data": 'oldPrice: 499.00, updatedPrice: 599.00',
        "expected_result": "Cart Service recalculates cart using current active catalog price (599.00 INR) and returns notification 'Price of TSHIRT-01 has changed'.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_010",
        "title": "Verify anonymous cart merge upon customer login",
        "preconditions": "Guest user adds Item 1 to anonymous cart (stored in guest session / Redis). Customer has Item 2 in saved DB cart.",
        "steps": "1. Guest user logs in with registered customer credentials.\n2. Retrieve customer cart after authentication.",
        "test_data": 'Guest Cart: [Item 1], User Cart: [Item 2]',
        "expected_result": "HTTP 200 OK. Guest cart merged into customer DB cart. Final cart contains both Item 1 and Item 2.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_011",
        "title": "Verify cart persistence across user logout and re-login on different devices",
        "preconditions": "Customer adds 3 items to cart on Web browser.",
        "steps": "1. Customer logs out from Web browser.\n2. Customer logs in on Mobile App using same credentials.\n3. Send GET /api/v1/cart on Mobile App.",
        "test_data": 'Customer ID: 101',
        "expected_result": "All 3 items with exact quantities and selected variants persist and load correctly on the Mobile App.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_CRT_012",
        "title": "Verify Indian GST tax calculation rules (Intra-state CGST + SGST vs Inter-state IGST)",
        "preconditions": "Store location is Karnataka (KA). Tax rate is 18%.",
        "steps": "1. Calculate cart with delivery address in Karnataka (Intra-state).\n2. Calculate cart with delivery address in Maharashtra (Inter-state).",
        "test_data": 'Subtotal: 1000.00. 1. Delivery KA. 2. Delivery MH.',
        "expected_result": "1. Intra-state: CGST 9% (90.00 INR) + SGST 9% (90.00 INR), IGST = 0.\n2. Inter-state: IGST 18% (180.00 INR), CGST = 0, SGST = 0. Total tax is identical.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 6: PROMOTIONS, COUPONS & LOYALTY POINTS (TC_PRM_001 to TC_PRM_010)
    # =========================================================================
    {
        "tc_id": "TC_PRM_001",
        "title": "Verify applying valid flat discount coupon meeting minimum order value requirement",
        "preconditions": "Coupon 'FLAT200' gives 200 INR off on min order 1500 INR. Cart subtotal = 1800 INR.",
        "steps": "1. Send POST /api/v1/cart/coupon with code: 'FLAT200'.\n2. Inspect discount, subtotal, and grand total.",
        "test_data": 'code: "FLAT200", cartSubtotal: 1800.00',
        "expected_result": "HTTP 200 OK. Coupon applied. Discount = 200.00 INR; grand total = 1600.00 INR.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PRM_002",
        "title": "Verify applying percentage coupon with maximum discount cap",
        "preconditions": "Coupon 'SAVE20' gives 20% discount up to max cap 500 INR. Cart subtotal = 4000 INR (20% would be 800 INR).",
        "steps": "1. Send POST /api/v1/cart/coupon with code: 'SAVE20'.\n2. Check applied discount amount.",
        "test_data": 'code: "SAVE20", cartSubtotal: 4000.00, maxDiscountCap: 500.00',
        "expected_result": "HTTP 200 OK. Discount is capped at exactly 500.00 INR (not 800.00 INR). Grand total = 3500.00 INR.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PRM_003",
        "title": "Verify coupon rejection when cart subtotal is 1 INR below minimum order value",
        "preconditions": "Coupon 'BIG500' requires min order 2500.00 INR. Cart subtotal = 2499.00 INR.",
        "steps": "1. Send POST /api/v1/cart/coupon with code: 'BIG500'.\n2. Inspect response error.",
        "test_data": 'code: "BIG500", minOrder: 2500.00, subtotal: 2499.00',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'COUPON_MIN_ORDER_NOT_MET' ('Cart value 2499.00 is below required minimum of 2500.00').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PRM_004",
        "title": "Verify coupon date validity boundary (Before valid_from, during validity, after valid_to)",
        "preconditions": "Coupon valid from 2026-11-01T00:00:00Z to 2026-11-04T23:59:59Z.",
        "steps": "1. Test coupon application at 2026-10-31T23:59:59Z.\n2. Test coupon application at 2026-11-02T12:00:00Z.\n3. Test coupon application at 2026-11-05T00:00:01Z.",
        "test_data": 'code: "DIWALI2026"',
        "expected_result": "Step 1 returns 422 ('Coupon not yet active'). Step 2 returns 200 OK (applied). Step 3 returns 422 ('Coupon has expired').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PRM_005",
        "title": "Verify coupon overall usage limit exhaustion",
        "preconditions": "Coupon 'FIRST100' has total usage_limit = 100. Currently used 100 times.",
        "steps": "1. Customer attempts to apply coupon 'FIRST100'.\n2. Inspect response.",
        "test_data": 'code: "FIRST100"',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'COUPON_USAGE_LIMIT_EXCEEDED' ('This coupon code has reached its maximum usage limit').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PRM_006",
        "title": "Verify coupon per-user usage limit enforcement (e.g. 1 use per customer)",
        "preconditions": "Customer ID 101 has already completed an order using coupon 'WELCOME50'.",
        "steps": "1. Customer ID 101 adds items to cart and submits coupon 'WELCOME50'.\n2. Observe response.",
        "test_data": 'code: "WELCOME50", customerId: 101',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'COUPON_ALREADY_USED_BY_USER' ('You have already used this coupon code').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_PRM_007",
        "title": "Verify coupon stacking is disallowed (Only 1 coupon per order)",
        "preconditions": "Cart has coupon 'SAVE100' currently applied.",
        "steps": "1. Submit POST /api/v1/cart/coupon with code 'FESTIVE50'.\n2. Observe response.",
        "test_data": 'appliedCoupon: "SAVE100", newCoupon: "FESTIVE50"',
        "expected_result": "HTTP 409 Conflict. Error message 'Coupon already applied. Remove current coupon to apply a new one'. Stacking denied.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_PRM_008",
        "title": "Verify removing coupon from cart recalculates original subtotal and grand total",
        "preconditions": "Cart subtotal = 2000.00, discount = 200.00, grand total = 1800.00.",
        "steps": "1. Send DELETE /api/v1/cart/coupon.\n2. Retrieve cart via GET /api/v1/cart.",
        "test_data": 'couponCode: "SAVE200"',
        "expected_result": "HTTP 200 OK. Coupon removed. Discount becomes 0.00; grand total restored to 2000.00 INR.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PRM_009",
        "title": "Verify loyalty points earning on successful order completion (1 point per 100 INR spent)",
        "preconditions": "Customer loyalty_points = 50. Customer completes order of 2500.00 INR.",
        "steps": "1. Payment webhook confirmed.\n2. Check customers table loyalty_points balance.",
        "test_data": 'orderTotal: 2500.00, currentPoints: 50',
        "expected_result": "Customer earns 25 points. New balance = 75 points. Record inserted in loyalty_transactions table.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PRM_010",
        "title": "Verify loyalty points redemption against order total and points reversal on order cancellation",
        "preconditions": "Customer has 100 points (1 point = 1 INR discount). Cart total = 1000.00 INR.",
        "steps": "1. Customer redeems 100 points at checkout (Total becomes 900.00 INR).\n2. Order is created and then cancelled before shipping.\n3. Check customer points balance.",
        "test_data": 'redeemedPoints: 100',
        "expected_result": "Step 1: 100 points deducted, balance becomes 0. Step 2: On cancellation, 100 points reversed back to customer balance (balance = 100).",
        "priority": "High",
        "type": "Positive"
    },

    # =========================================================================
    # MODULE 7: ORDER MANAGEMENT & STATE MACHINE (TC_ORD_001 to TC_ORD_016)
    # =========================================================================
    {
        "tc_id": "TC_ORD_001",
        "title": "Verify order creation from cart with delivery address, payment method, and Idempotency-Key",
        "preconditions": "Customer logged in; cart has valid items; address ID 55 belongs to customer.",
        "steps": "1. Send POST /api/v1/orders with addressId: 55, paymentMethod: 'UPI', Header: Idempotency-Key.\n2. Verify response.",
        "test_data": 'addressId: 55, paymentMethod: "UPI", Idempotency-Key: "idemp-uuid-001"',
        "expected_result": "HTTP 201 Created. Response returns orderId, orderNo: 'RH-2026-XXXXXX', status: 'CREATED', subtotal, tax, total. Cart cleared; stock reserved.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_002",
        "title": "Verify order placement fails when cart is empty",
        "preconditions": "Customer logged in with empty cart.",
        "steps": "1. Send POST /api/v1/orders with valid addressId and paymentMethod.\n2. Inspect response.",
        "test_data": 'addressId: 55, paymentMethod: "UPI"',
        "expected_result": "HTTP 400 Bad Request / 422 Unprocessable Entity. Error code 'EMPTY_CART' ('Cannot place an order with an empty cart').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_ORD_003",
        "title": "Verify order placement fails when delivery address does not belong to the authenticated user",
        "preconditions": "Address ID 99 belongs to Customer B. Customer A is authenticated.",
        "steps": "1. Customer A sends POST /api/v1/orders with addressId: 99.\n2. Inspect response.",
        "test_data": 'addressId: 99 (belongs to another user)',
        "expected_result": "HTTP 403 Forbidden / 422 Unprocessable Entity. Error code 'INVALID_ADDRESS' ('Address does not belong to authenticated user').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_ORD_004",
        "title": "Verify complete order state transition: CREATED -> PAID on payment confirmation",
        "preconditions": "Order in status 'CREATED'; payment pending.",
        "steps": "1. Gateway confirms payment capture.\n2. Check orders and order_status_history tables.",
        "test_data": 'orderId: 9001, event: "payment.captured"',
        "expected_result": "Order status updated to 'PAID'. Transition logged in order_status_history with actor 'SYSTEM_WEBHOOK' and UTC timestamp.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_005",
        "title": "Verify order state transition: PAID -> PACKED when warehouse staff completes packing",
        "preconditions": "Order in status 'PAID'.",
        "steps": "1. Warehouse staff calls PUT /api/v1/orders/9001/status with status: 'PACKED'.\n2. Inspect response and history.",
        "test_data": 'orderId: 9001, status: "PACKED"',
        "expected_result": "HTTP 200 OK. Order status updated to 'PACKED'. Status history records warehouse staff user ID.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_006",
        "title": "Verify order state transition: PACKED -> SHIPPED with mandatory courier tracking details",
        "preconditions": "Order in status 'PACKED'.",
        "steps": "1. Staff calls PUT /api/v1/orders/9001/status with status: 'SHIPPED', courier: 'BlueDart', trackingNumber: 'BLUEDART-88219'.\n2. Verify notifications.",
        "test_data": 'status: "SHIPPED", courier: "BlueDart", trackingNumber: "BLUEDART-88219"',
        "expected_result": "HTTP 200 OK. Status updated to 'SHIPPED'. Courier and tracking saved. Push notification & SMS sent to customer.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_007",
        "title": "Verify order state transition: SHIPPED -> DELIVERED on courier delivery confirmation",
        "preconditions": "Order in status 'SHIPPED'.",
        "steps": "1. Courier webhook or staff marks order as 'DELIVERED'.\n2. Verify delivered_at timestamp.",
        "test_data": 'orderId: 9001, status: "DELIVERED"',
        "expected_result": "HTTP 200 OK. Status updated to 'DELIVERED'. delivered_at set to current UTC time. 7-day return window starts.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_008",
        "title": "Verify customer cancellation before shipping (Status: PAID) restores stock and triggers gateway refund",
        "preconditions": "Order in status 'PAID'. Customer initiates cancellation.",
        "steps": "1. Customer sends POST /api/v1/orders/9001/cancel with reason.\n2. Check order status, inventory, and payment refund.",
        "test_data": 'orderId: 9001, reason: "Ordered by mistake"',
        "expected_result": "HTTP 200 OK. Status becomes 'CANCELLED'. Inventory committed stock restored. Refund record created with status 'INITIATED'.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_009",
        "title": "Verify cancellation rejection when order is already in 'SHIPPED' or 'DELIVERED' status",
        "preconditions": "Order status is 'SHIPPED'.",
        "steps": "1. Customer sends POST /api/v1/orders/9001/cancel.\n2. Inspect response error.",
        "test_data": 'orderId: 9001, status: "SHIPPED"',
        "expected_result": "HTTP 409 Conflict. Error code 'ILLEGAL_STATE_TRANSITION' ('Order cannot be cancelled once shipped; please initiate a return after delivery').",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_ORD_010",
        "title": "Verify illegal state machine transitions are blocked (e.g. CREATED -> SHIPPED, DELIVERED -> CANCELLED)",
        "preconditions": "Order in status 'CREATED'.",
        "steps": "1. Attempt to force status update directly to 'SHIPPED'.\n2. On a DELIVERED order, attempt update to 'CANCELLED'.",
        "test_data": '1. status: "SHIPPED"\n2. status: "CANCELLED"',
        "expected_result": "HTTP 409 Conflict. Error code 'INVALID_STATE_TRANSITION' with allowed transitions list. Database status unchanged.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_ORD_011",
        "title": "Verify return request submitted on Day 7 after delivery is accepted (Boundary: Day 7)",
        "preconditions": "Order delivered exactly 6 days 23 hours ago.",
        "steps": "1. Customer sends POST /api/v1/orders/9001/return with return reason and item details.\n2. Store Manager reviews and approves return.",
        "test_data": 'orderId: 9001, deliveredAt: now - 6 days 23 hours, reason: "Defective item"',
        "expected_result": "HTTP 200 OK. Return request approved. Order status updated to 'RETURNED'. Stock restored; gateway refund initiated.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_ORD_012",
        "title": "Verify return request submitted after 7 days of delivery is rejected (Boundary: Day 8)",
        "preconditions": "Order delivered 7 days 2 hours ago (> 7 calendar days).",
        "steps": "1. Customer sends POST /api/v1/orders/9001/return.\n2. Inspect response error.",
        "test_data": 'orderId: 9001, deliveredAt: now - 7 days 2 hours',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'RETURN_WINDOW_EXPIRED' ('Returns are only eligible within 7 days of delivery').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_ORD_013",
        "title": "Verify partial return of specific items from a multi-item order",
        "preconditions": "Order had Item A (1000 INR) and Item B (500 INR). Both delivered.",
        "steps": "1. Customer requests return for only Item B.\n2. Manager approves return of Item B.\n3. Check inventory and refund.",
        "test_data": 'orderId: 9002, items: [{sku: "ITEM-B", qty: 1}]',
        "expected_result": "HTTP 200 OK. Order status becomes 'PARTIALLY_RETURNED'. Item B stock restored. Refund of 500.00 INR initiated.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_014",
        "title": "Verify GST-compliant invoice PDF generation and download",
        "preconditions": "Order in 'PAID' or 'DELIVERED' status.",
        "steps": "1. Send GET /api/v1/orders/9001/invoice.\n2. Validate Content-Type, invoice headers, and PDF layout.",
        "test_data": 'orderId: 9001',
        "expected_result": "HTTP 200 OK. Content-Type: application/pdf. Contains seller GSTIN, buyer name, HSN codes, tax split (CGST+SGST or IGST), and total in INR.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_015",
        "title": "Verify customer order listing with status filtering, date range, and pagination",
        "preconditions": "Customer has 15 historical orders in various states.",
        "steps": "1. Send GET /api/v1/orders?status=DELIVERED&page=1&size=10.\n2. Inspect returned orders.",
        "test_data": 'status: "DELIVERED", page: 1, size: 10',
        "expected_result": "HTTP 200 OK. Returns only orders with status DELIVERED belonging to authenticated customer with correct pagination metadata.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_ORD_016",
        "title": "Verify high concurrency race condition: Two customers checking out the last stock unit simultaneously",
        "preconditions": "SKU 'PREMIUM-01' has available stock = 1 unit.",
        "steps": "1. User A and User B submit POST /api/v1/orders for SKU 'PREMIUM-01' at exact same millisecond.\n2. Verify responses.",
        "test_data": 'User A: qty 1, User B: qty 1, Available: 1',
        "expected_result": "One user receives HTTP 201 Created and reserves the unit. The other receives HTTP 409 Conflict ('INSUFFICIENT_STOCK'). Stock is never negative.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 8: PAYMENTS & GATEWAY INTEGRATION (TC_PAY_001 to TC_PAY_014)
    # =========================================================================
    {
        "tc_id": "TC_PAY_001",
        "title": "Verify payment initiation with gateway returns tokenized checkout session",
        "preconditions": "Order in CREATED status; gateway sandbox configured.",
        "steps": "1. Send POST /api/v1/payments/initiate with orderId: 9001, amount: 1618.20, method: 'UPI', Header: Idempotency-Key.\n2. Inspect response.",
        "test_data": 'orderId: 9001, amount: 1618.20, method: "UPI", Idempotency-Key: "pay-key-101"',
        "expected_result": "HTTP 200 OK. Returns gateway order token / checkout URL and gateway_ref. Payment record created in payments table with status 'INITIATED'.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_002",
        "title": "Verify gateway webhook callback processing with valid HMAC SHA256 signature",
        "preconditions": "Payment in 'INITIATED' status with gateway_ref 'pay_gw_501'.",
        "steps": "1. Send POST /api/v1/payments/webhook with valid payload and matching HMAC signature in X-Signature header.\n2. Check DB records.",
        "test_data": 'Header: X-Signature: <valid_hmac>, Payload: {"event": "payment.captured", "gateway_ref": "pay_gw_501", "amount": 1618.20}',
        "expected_result": "HTTP 200 OK. Signature validated. Payment status updated to 'SUCCESS'. Order status updated to 'PAID'. Domain event 'PaymentSucceeded' published.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_003",
        "title": "Verify gateway webhook rejected when HMAC signature is invalid, missing, or tampered",
        "preconditions": "Payment service running with webhook HMAC secret.",
        "steps": "1. Send webhook with missing X-Signature header.\n2. Send webhook with tampered body or invalid signature.",
        "test_data": 'Header: X-Signature: "forged_signature_hash"',
        "expected_result": "HTTP 401 Unauthorized / 403 Forbidden. Error 'INVALID_WEBHOOK_SIGNATURE'. Webhook payload ignored; no database changes made.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_PAY_004",
        "title": "Verify webhook idempotency when duplicate payment webhook is delivered (At-least-once delivery)",
        "preconditions": "Payment 'pay_gw_501' already processed and marked 'SUCCESS'; order status is 'PAID'.",
        "steps": "1. Gateway delivers the exact same webhook payload a second time.\n2. Check order status history and inventory.",
        "test_data": 'Duplicate payload for gateway_ref: "pay_gw_501"',
        "expected_result": "HTTP 200 OK. Webhook recognized as duplicate via gateway_ref. Acknowledged safely without double state change or double stock decrement.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PAY_005",
        "title": "Verify API idempotency on POST /payments/initiate with duplicate Idempotency-Key",
        "preconditions": "Initial payment initiation succeeded with Idempotency-Key 'key-888'.",
        "steps": "1. Client resends identical POST /payments/initiate request with same Idempotency-Key 'key-888' due to network timeout.",
        "test_data": 'Header: Idempotency-Key: "key-888", orderId: 9001',
        "expected_result": "HTTP 200 OK. Service returns cached previous checkout session without initiating a new duplicate charge or creating duplicate payment record.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PAY_006",
        "title": "Verify payment failure webhook updates payment and order status to PAYMENT_FAILED",
        "preconditions": "Payment in 'INITIATED' status.",
        "steps": "1. Gateway sends webhook with event 'payment.failed' and failure_reason: 'INSUFFICIENT_FUNDS'.\n2. Check payment and order state.",
        "test_data": 'event: "payment.failed", gateway_ref: "pay_gw_502", code: "INSUFFICIENT_FUNDS"',
        "expected_result": "HTTP 200 OK. Payment status marked 'FAILED'. Order remains in 'CREATED' (unpaid) to allow customer to retry payment within 15-minute window.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_007",
        "title": "Verify full refund initiation through gateway upon manager return approval",
        "preconditions": "Order 9001 returned and approved; originally paid via UPI (amount: 1618.20 INR).",
        "steps": "1. Manager calls POST /api/v1/payments/{paymentId}/refund with full amount.\n2. Payment service invokes Gateway Refund API.",
        "test_data": 'paymentId: 501, amount: 1618.20, reason: "Customer Return Approved"',
        "expected_result": "HTTP 200 OK. Gateway refund initiated. Record added to 'refunds' table with status 'COMPLETED'. Refund credited to original UPI VPA.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_008",
        "title": "Verify partial refund initiation for specific item value from multi-item order",
        "preconditions": "Order paid total 2500.00 INR. One item worth 800.00 INR is returned.",
        "steps": "1. Manager calls POST /api/v1/payments/{paymentId}/refund with amount: 800.00.\n2. Check refunds table and remaining refundable balance.",
        "test_data": 'paymentId: 502, amount: 800.00',
        "expected_result": "HTTP 200 OK. Gateway executes 800.00 INR refund. Remaining refundable balance on payment updated to 1700.00 INR.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_009",
        "title": "Verify refund rejection when refund amount exceeds total paid amount",
        "preconditions": "Order paid total 1000.00 INR. Previous partial refund of 600.00 INR already processed (remaining: 400.00 INR).",
        "steps": "1. Attempt to initiate another refund of 500.00 INR.\n2. Inspect response error.",
        "test_data": 'paymentId: 503, refundAmount: 500.00, remainingBalance: 400.00',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'EXCESSIVE_REFUND_AMOUNT' ('Refund amount cannot exceed remaining refundable balance of 400.00').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PAY_010",
        "title": "Verify refund webhook processing updates refund status to SETTLED",
        "preconditions": "Refund in status 'INITIATED' with gateway_refund_ref 'ref_gw_99'.",
        "steps": "1. Gateway sends webhook event 'refund.processed'.\n2. Check refunds table and customer notification.",
        "test_data": 'event: "refund.processed", gateway_refund_ref: "ref_gw_99"',
        "expected_result": "HTTP 200 OK. Refund status updated to 'SETTLED'. Notification sent to customer with expected bank credit date.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_011",
        "title": "Verify PCI-DSS scope reduction: No raw credit/debit card numbers or CVV stored in logs or DB",
        "preconditions": "Customer completes card payment on checkout page.",
        "steps": "1. Submit card payment.\n2. Inspect database 'payments' table, application logs, and Redis caches for 16-digit PAN or 3-digit CVV.",
        "test_data": 'Card: 4111-XXXX-XXXX-1111, CVV: 123',
        "expected_result": "Raw card number and CVV are never stored or logged. Only gateway token and masked card number (e.g., '**** **** **** 1111') exist.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_PAY_012",
        "title": "Verify Cash on Delivery (COD) payment flow",
        "preconditions": "Customer selects paymentMethod: 'COD' at checkout.",
        "steps": "1. Submit POST /api/v1/orders with paymentMethod: 'COD'.\n2. Verify order status and stock reservation.\n3. Courier collects cash at delivery and marks payment collected.",
        "test_data": 'paymentMethod: "COD", orderTotal: 1200.00',
        "expected_result": "Order created in status 'PLACED'/'CONFIRMED' with payment status 'PENDING_COD'. Stock reserved. Payment marked 'PAID' upon delivery confirmation.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_PAY_013",
        "title": "Verify Cash on Delivery (COD) eligibility restriction (e.g. max order value 50,000 INR)",
        "preconditions": "Business rule restricts COD for orders above 50,000 INR.",
        "steps": "1. Attempt checkout with COD for order total = 55,000 INR.\n2. Inspect response error.",
        "test_data": 'paymentMethod: "COD", orderTotal: 55000.00',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'COD_NOT_ELIGIBLE' ('Cash on delivery is not available for orders exceeding 50,000 INR').",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_PAY_014",
        "title": "Verify payment gateway adapter timeout and circuit breaker handling",
        "preconditions": "External payment gateway simulator configured with 10-second latency.",
        "steps": "1. Client calls POST /payments/initiate.\n2. Verify adapter timeout (5s).\n3. Trigger 5 consecutive timeouts to trip circuit breaker.",
        "test_data": 'Mock gateway timeout: 10s',
        "expected_result": "Call times out after 5s returning HTTP 504 Gateway Timeout. After 5 failures, circuit breaker opens returning HTTP 503 Service Unavailable immediately.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 9: IN-STORE POINT OF SALE (POS) (TC_POS_001 to TC_POS_010)
    # =========================================================================
    {
        "tc_id": "TC_POS_001",
        "title": "Verify Cashier scans product barcode via USB/Bluetooth scanner and product is retrieved in < 300ms",
        "preconditions": "Cashier logged into POS console; barcode scanner active in HID keyboard mode.",
        "steps": "1. Scan barcode '8901234567890'.\n2. Measure API response latency for GET /api/v1/products?sku=SH-001.\n3. Check POS screen.",
        "test_data": 'Barcode: "8901234567890" (SKU: "SH-001")',
        "expected_result": "Product details (name: 'Cotton Shirt', price: 899.00, GST) populated in active billing ticket in < 300 ms.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_002",
        "title": "Verify scanning same barcode repeatedly increments line item quantity in POS cart",
        "preconditions": "POS ticket has SKU 'SH-001' with quantity = 1.",
        "steps": "1. Cashier scans barcode '8901234567890' two more times.\n2. Observe POS ticket line items.",
        "test_data": 'Barcode: "8901234567890" scanned twice',
        "expected_result": "Single row for SKU 'SH-001' with quantity incremented to 3; subtotal and tax recalculated automatically.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_003",
        "title": "Verify POS error handling when cashier scans invalid, non-existent, or deactivated barcode",
        "preconditions": "POS console active.",
        "steps": "1. Cashier scans barcode '0000000000000' not present in catalog.\n2. Observe POS terminal response.",
        "test_data": 'Barcode: "0000000000000"',
        "expected_result": "POS console displays prominent audible and visual alert 'Barcode Not Recognized'. Current billing ticket remains intact.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_POS_004",
        "title": "Verify complete POS checkout with Cash payment and accurate change calculation",
        "preconditions": "POS ticket total = 1798.00 INR.",
        "steps": "1. Cashier enters cashTendered: 2000.00 INR and clicks Complete Sale.\n2. Check response and cash drawer trigger.",
        "test_data": 'billTotal: 1798.00, cashTendered: 2000.00, storeId: "ST-01", channel: "POS"',
        "expected_result": "HTTP 201 Created. Order saved with channel = 'POS', status = 'PAID'. Change displayed: 202.00 INR. Store inventory decremented immediately.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_005",
        "title": "Verify POS checkout rejection when cash tendered is less than total bill amount",
        "preconditions": "POS ticket total = 1798.00 INR.",
        "steps": "1. Cashier enters cashTendered: 1500.00 INR and attempts checkout.\n2. Inspect POS prompt.",
        "test_data": 'billTotal: 1798.00, cashTendered: 1500.00',
        "expected_result": "Checkout blocked. Error message 'Tendered cash is insufficient (Shortage: 298.00 INR)'. Sale not completed.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_POS_006",
        "title": "Verify POS split payment (Partial Cash + Partial UPI/Card)",
        "preconditions": "POS ticket total = 3000.00 INR.",
        "steps": "1. Select Split Tender: 1000.00 Cash + 2000.00 UPI.\n2. Customer scans UPI QR for 2000.00 and confirms.\n3. Cashier confirms 1000.00 cash.",
        "test_data": 'Split: Cash = 1000.00, UPI = 2000.00, Total = 3000.00',
        "expected_result": "HTTP 201 Created. Two payment records created under order (1000 Cash, 2000 UPI). Order marked 'PAID'.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_007",
        "title": "Verify POS thermal receipt layout and GST compliance (80mm format)",
        "preconditions": "POS sale completed successfully.",
        "steps": "1. Cashier clicks 'Print Receipt'.\n2. Inspect thermal printer spool payload.",
        "test_data": 'orderId: 9005',
        "expected_result": "Payload formatted for ESC/POS printer. Includes store header, GSTIN, invoice number, itemized rows, tax breakdown, and total.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_008",
        "title": "Verify digital receipt delivery via SMS and WhatsApp to walk-in customer mobile",
        "preconditions": "POS order completed.",
        "steps": "1. Cashier enters customer mobile '+919876543210' for e-receipt.\n2. Check notification queue.",
        "test_data": 'mobile: "+919876543210"',
        "expected_result": "SMS delivered to customer containing secure short link to digital GST invoice and warranty receipt.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_009",
        "title": "Verify Cashier shift opening and closing cash reconciliation (Cash Drawer reconciliation)",
        "preconditions": "Cashier begins shift with opening float of 5000.00 INR.",
        "steps": "1. Complete 10 cash transactions totaling 12,500.00 INR.\n2. Cashier performs shift close with counted cash: 17,500.00 INR.",
        "test_data": 'openingFloat: 5000.00, cashSales: 12500.00, closingCount: 17500.00',
        "expected_result": "System calculates expected cash = 17,500.00 INR. Variance = 0.00 INR. Shift report printed and signed.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_POS_010",
        "title": "Verify POS offline billing capability during transient network disconnection",
        "preconditions": "POS terminal loses internet connection to backend API.",
        "steps": "1. Scan items in offline mode.\n2. Complete sale (stored in IndexedDB/local storage).\n3. Re-establish network connectivity.",
        "test_data": 'Offline sales queue: 2 orders',
        "expected_result": "POS allows billing in offline mode with cached catalog. Upon reconnection, offline orders sync to backend, stock decrements, and receipts are confirmed.",
        "priority": "High",
        "type": "Boundary"
    },

    # =========================================================================
    # MODULE 10: MULTI-CHANNEL NOTIFICATIONS (TC_NTF_001 to TC_NTF_008)
    # =========================================================================
    {
        "tc_id": "TC_NTF_001",
        "title": "Verify order confirmation email dispatched with invoice PDF attachment upon payment success",
        "preconditions": "Customer email 'user@example.com' registered; event 'PaymentSucceeded' published.",
        "steps": "1. Notification Service consumes 'PaymentSucceeded' event.\n2. Inspect SMTP / Email mock queue.",
        "test_data": 'orderId: 9001, email: "user@example.com"',
        "expected_result": "Email dispatched with subject 'RetailHub Order Confirmation #RH-2026-009001'. GST invoice PDF attached. Status 'SENT' in notification_log.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_002",
        "title": "Verify SMS notification dispatched for order placed and payment confirmed",
        "preconditions": "SMS provider gateway adapter active.",
        "steps": "1. Event 'PaymentSucceeded' published.\n2. Inspect SMS gateway outgoing request payload.",
        "test_data": 'mobile: "+919876543210", orderNo: "RH-2026-009001"',
        "expected_result": "SMS sent with DLT-approved template containing order number, paid amount, and tracking link.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_003",
        "title": "Verify mobile push notification dispatched when order status changes to SHIPPED",
        "preconditions": "Customer mobile app device push token registered with FCM/APNs.",
        "steps": "1. Staff updates order to SHIPPED with tracking number.\n2. Event 'OrderShipped' published.\n3. Verify push notification delivery.",
        "test_data": 'orderId: 9001, trackingNumber: "BLUEDART-88219"',
        "expected_result": "Push notification received on customer device: 'Your RetailHub order has shipped! Track with BlueDart: BLUEDART-88219'.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_004",
        "title": "Verify delivery confirmation notification dispatched on order status DELIVERED",
        "preconditions": "Order marked DELIVERED.",
        "steps": "1. Event 'OrderDelivered' published.\n2. Check SMS and Push notification queues.",
        "test_data": 'orderId: 9001',
        "expected_result": "SMS and Push notification dispatched thanking customer, confirming delivery, and providing return policy details (7-day window).",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_005",
        "title": "Verify refund processed notification dispatched with refund reference number",
        "preconditions": "Event 'RefundProcessed' published by Payment Service.",
        "steps": "1. Notification Service processes event.\n2. Check email and SMS queues.",
        "test_data": 'orderId: 9001, refundAmount: 1618.20, gatewayRef: "ref_gw_998"',
        "expected_result": "Email and SMS sent detailing refund amount 1618.20 INR, bank reference number, and expected settlement window (3-5 business days).",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_006",
        "title": "Verify low-stock email alert dispatched to Store Manager when inventory drops below reorder level",
        "preconditions": "Event 'StockLow' published for SKU 'SH-001' at Store ST-01.",
        "steps": "1. Notification Service processes 'StockLow'.\n2. Inspect email sent to store manager.",
        "test_data": 'sku: "SH-001", storeId: "ST-01", currentQty: 5, reorderLevel: 10',
        "expected_result": "Email alert delivered to store manager with subject 'LOW STOCK ALERT: SKU SH-001 at Store ST-01' prompting reorder.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_NTF_007",
        "title": "Verify notification retry mechanism with exponential backoff when third-party SMS/Email gateway fails",
        "preconditions": "Mock SMS provider returns HTTP 503 Service Unavailable.",
        "steps": "1. Trigger notification dispatch.\n2. Observe retry attempts in notification_log table.",
        "test_data": 'orderId: 9001, mockStatus: 503',
        "expected_result": "Notification Service retries at 1s, 2s, 4s, 8s intervals. If all fail, status marked 'FAILED' in notification_log without crashing service.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_NTF_008",
        "title": "Verify customer communication preference suppression (Do-Not-Disturb / Marketing opt-out)",
        "preconditions": "Customer has opted out of promotional SMS in profile preferences.",
        "steps": "1. Admin broadcasts promotional campaign message.\n2. Inspect recipient list.",
        "test_data": 'campaignId: "FESTIVE_BLAST"',
        "expected_result": "Customer is excluded from promotional broadcast. Transactional messages (OTP, order updates) continue to be delivered.",
        "priority": "Med",
        "type": "Positive"
    },

    # =========================================================================
    # MODULE 11: REPORTING & ANALYTICS (TC_RPT_001 to TC_RPT_008)
    # =========================================================================
    {
        "tc_id": "TC_RPT_001",
        "title": "Verify sales report generation by date range, store, and channel (WEB / APP / POS)",
        "preconditions": "Sales data populated across multiple dates and stores.",
        "steps": "1. Manager calls GET /api/v1/reports/sales?startDate=2026-11-01&endDate=2026-11-04&storeId=ST-01.\n2. Inspect report data.",
        "test_data": 'startDate: "2026-11-01", endDate: "2026-11-04", storeId: "ST-01"',
        "expected_result": "HTTP 200 OK. Report aggregates total orders, gross sales, net sales, total tax collected, and channel breakup (WEB, APP, POS).",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_RPT_002",
        "title": "Verify sales report date validation when startDate is greater than endDate",
        "preconditions": "Manager authenticated.",
        "steps": "1. Send GET /api/v1/reports/sales?startDate=2026-11-10&endDate=2026-11-04.\n2. Inspect response.",
        "test_data": 'startDate: "2026-11-10", endDate: "2026-11-04"',
        "expected_result": "HTTP 422 Unprocessable Entity. Error code 'INVALID_DATE_RANGE' ('startDate cannot be after endDate').",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_RPT_003",
        "title": "Verify sales report date validation when date range exceeds maximum allowed window (e.g. 365 days)",
        "preconditions": "Manager authenticated.",
        "steps": "1. Request sales report spanning 2 years (e.g. 2024-01-01 to 2026-01-01).\n2. Inspect response error.",
        "test_data": 'startDate: "2024-01-01", endDate: "2026-01-01"',
        "expected_result": "HTTP 422 Unprocessable Entity. Error 'DATE_RANGE_EXCEEDED' ('Date range cannot exceed 365 days. Use data warehouse export for multi-year queries').",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_RPT_004",
        "title": "Verify inventory valuation report generation by store",
        "preconditions": "Inventory table populated with SKUs, cost prices, and selling prices.",
        "steps": "1. Manager calls GET /api/v1/reports/inventory?storeId=ST-01.\n2. Inspect valuation metrics.",
        "test_data": 'storeId: "ST-01"',
        "expected_result": "HTTP 200 OK. Report calculates total inventory count, total cost valuation, total retail valuation, and items below reorder level.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_RPT_005",
        "title": "Verify low-stock report generation filtering only items at or below reorder level",
        "preconditions": "10 SKUs in DB: 3 SKUs have qty <= reorder_level, 7 SKUs have qty > reorder_level.",
        "steps": "1. Call GET /api/v1/reports/inventory/low-stock?storeId=ST-01.\n2. Inspect returned list.",
        "test_data": 'storeId: "ST-01"',
        "expected_result": "HTTP 200 OK. Returns exactly the 3 low-stock SKUs with currentQty, reorderLevel, and recommended reorder quantity.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_RPT_006",
        "title": "Verify sales report export to CSV format",
        "preconditions": "Manager authenticated.",
        "steps": "1. Send GET /api/v1/reports/sales?format=csv&startDate=2026-11-01&endDate=2026-11-04.\n2. Inspect response headers and content.",
        "test_data": 'format: "csv"',
        "expected_result": "HTTP 200 OK. Content-Type: text/csv. Content-Disposition: attachment; filename=sales_report_*.csv. CSV rows match query figures.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_RPT_007",
        "title": "Verify sales report export to Excel format (.xlsx)",
        "preconditions": "Manager authenticated.",
        "steps": "1. Send GET /api/v1/reports/sales?format=excel&startDate=2026-11-01&endDate=2026-11-04.\n2. Inspect response headers and Excel structure.",
        "test_data": 'format: "excel"',
        "expected_result": "HTTP 200 OK. Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet. Valid Excel file with styled headers and data.",
        "priority": "Med",
        "type": "Positive"
    },
    {
        "tc_id": "TC_RPT_008",
        "title": "Verify Store Manager restricted from viewing financial reports of another store",
        "preconditions": "Manager A assigned to Store ST-01; Store B is ST-02.",
        "steps": "1. Manager A calls GET /api/v1/reports/sales?storeId=ST-02.\n2. Inspect response.",
        "test_data": 'Manager A token, target storeId: "ST-02"',
        "expected_result": "HTTP 403 Forbidden. Error 'STORE_ACCESS_DENIED' ('Store managers may only access reports for their assigned store').",
        "priority": "High",
        "type": "Negative"
    },

    # =========================================================================
    # MODULE 12: SECURITY, AUDIT & NON-FUNCTIONAL EDGE (TC_SEC_001 to TC_SEC_014)
    # =========================================================================
    {
        "tc_id": "TC_SEC_001",
        "title": "Verify API resistance against SQL Injection in query filters and authentication inputs",
        "preconditions": "Public endpoints active.",
        "steps": "1. Send GET /api/v1/products?q=' OR '1'='1' --\n2. Send POST /api/v1/auth/login with email: \"' OR 1=1 --\".",
        "test_data": 'SQL payloads: "\' OR \'1\'=\'1", "admin\' --"',
        "expected_result": "No SQL syntax errors or unfiltered database dumps. ORM parameterized queries prevent injection; returns 200 with 0 results or 401.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_SEC_002",
        "title": "Verify API resistance against Cross-Site Scripting (XSS) in input payloads",
        "preconditions": "Customer and product management APIs active.",
        "steps": "1. Send POST /api/v1/customers/me/addresses with line1: '<script>alert(\"XSS\")</script>'.\n2. Inspect stored record.",
        "test_data": 'line1: "<script>alert(document.cookie)</script>"',
        "expected_result": "Payload sanitized or HTML-encoded before database persistence. Returned in JSON as safe string without execution.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_SEC_003",
        "title": "Verify rate limiting on public authentication endpoints (OWASP API Security)",
        "preconditions": "API gateway configured with max 10 requests per minute per IP on /auth/login.",
        "steps": "1. Send 11 rapid requests to POST /api/v1/auth/login within 30 seconds from same IP.\n2. Inspect 11th response.",
        "test_data": '11 POST requests to /api/v1/auth/login from IP 192.168.1.100',
        "expected_result": "Requests 1-10 processed. Request 11 receives HTTP 429 Too Many Requests with header 'Retry-After: 30'.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_SEC_004",
        "title": "Verify JWT token expiration and rejection after expiry time (15 minutes)",
        "preconditions": "Customer has valid JWT access token with 15-minute validity.",
        "steps": "1. Submit request with JWT at 14 minutes (valid).\n2. Wait until 15 minutes 5 seconds.\n3. Submit request with expired JWT.",
        "test_data": 'Header: Authorization: Bearer <JWT_Token>',
        "expected_result": "Step 1 returns HTTP 200 OK. Step 3 returns HTTP 401 Unauthorized with error 'TOKEN_EXPIRED'. User must refresh token.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_SEC_005",
        "title": "Verify JWT signature tampering detection (Secret/Key validation)",
        "preconditions": "Valid JWT issued by auth service.",
        "steps": "1. Manually alter payload role from 'CUSTOMER' to 'ADMIN'.\n2. Send request with tampered JWT without valid RS256 signature.",
        "test_data": 'Tampered JWT payload: {"role": "ADMIN"}',
        "expected_result": "HTTP 401 Unauthorized. Error 'INVALID_TOKEN_SIGNATURE'. Gateway drops request immediately.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_SEC_006",
        "title": "Verify Cross-Site Request Forgery (CSRF) and CORS header enforcement",
        "preconditions": "API gateway configured with allowed origin 'https://shop.retailhub.com'.",
        "steps": "1. Send request with Origin: 'https://malicious-site.com'.\n2. Inspect response CORS headers.",
        "test_data": 'Origin: "https://malicious-site.com"',
        "expected_result": "Gateway rejects pre-flight OPTIONS request with HTTP 403 Forbidden or omits 'Access-Control-Allow-Origin' header.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_SEC_007",
        "title": "Verify sensitive PII masking in application server logs and audit logs",
        "preconditions": "Customer registers and completes payment.",
        "steps": "1. Inspect container console logs and log aggregation (ELK/OpenSearch).\n2. Check password, credit card, and mobile number masking.",
        "test_data": 'User: rajesh.kumar@example.com, mobile: +919876543210',
        "expected_result": "Passwords completely suppressed. Email masked ('r***@example.com'), mobile masked ('+91*****43210'). No plain-text PII in logs.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_SEC_008",
        "title": "Verify immutable audit log entry created for sensitive operations (Price change, stock adjustment, role grant)",
        "preconditions": "Admin user modifies product price from 499.00 to 599.00.",
        "steps": "1. Admin updates price via PUT /api/v1/products/101.\n2. Query audit_logs table for entity 'products' and entity_id 101.",
        "test_data": 'entity: "products", action: "UPDATE_PRICE", old: 499.00, new: 599.00',
        "expected_result": "Record created in audit_logs table with actor_id, action, old_value, new_value, IP address, and UTC timestamp. Table is append-only.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_SEC_009",
        "title": "Verify system behavior under maximum request payload size limit (e.g. max 10MB)",
        "preconditions": "Product image upload endpoint active.",
        "steps": "1. Attempt to upload product image file of size 15 MB.\n2. Attempt upload of file size 9.5 MB.",
        "test_data": '1. File: 15MB.png\n2. File: 9.5MB.png',
        "expected_result": "Step 1 returns HTTP 413 Payload Too Large ('File size exceeds 10MB limit'). Step 2 processes successfully with HTTP 200 OK.",
        "priority": "Med",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_SEC_010",
        "title": "Verify API response latency SLA under standard load (< 500ms for 95% API calls, < 800ms for search)",
        "preconditions": "Staging environment loaded with 20,000 products; 500 concurrent virtual users simulated.",
        "steps": "1. Execute automated load test hitting GET /api/v1/products, GET /cart, and GET /orders.\n2. Measure 95th percentile (P95) latency.",
        "test_data": '500 concurrent virtual users over 10-minute test run',
        "expected_result": "P95 latency for standard APIs <= 500 ms; search API <= 800 ms. HTTP error rate < 0.1%. NFR-01 satisfied.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_SEC_011",
        "title": "Verify database transaction rollback on intermediate service failure (ACID compliance)",
        "preconditions": "Order placement workflow.",
        "steps": "1. Inject a failure into the order creation process right after stock reservation but before order row commit.\n2. Verify inventory state.",
        "test_data": 'Simulated failure during checkout transaction',
        "expected_result": "Database transaction rolls back completely. Reserved stock is unreserved; no orphaned order record created in database.",
        "priority": "High",
        "type": "Boundary"
    },
    {
        "tc_id": "TC_SEC_012",
        "title": "Verify health check and readiness endpoints for all microservices (/health and /ready)",
        "preconditions": "All microservices deployed on Kubernetes cluster.",
        "steps": "1. Call GET /health on Auth, Catalog, Inventory, Cart, Order, and Payment services.\n2. Simulate PostgreSQL disconnection on one service.",
        "test_data": 'Endpoints: /health, /ready',
        "expected_result": "When healthy: returns HTTP 200 OK with status: 'UP'. When database disconnected: /ready returns HTTP 503 Service Unavailable, triggering container restart.",
        "priority": "High",
        "type": "Positive"
    },
    {
        "tc_id": "TC_SEC_013",
        "title": "Verify SSL/TLS 1.2+ cipher suite enforcement and HTTP to HTTPS automatic redirection",
        "preconditions": "Edge gateway active.",
        "steps": "1. Attempt connection using unencrypted HTTP (http://api.retailhub.example.com).\n2. Attempt TLS 1.0 / TLS 1.1 handshake.",
        "test_data": 'Protocols: HTTP, TLS 1.0, TLS 1.2, TLS 1.3',
        "expected_result": "HTTP connection receives HTTP 301 Permanent Redirect to HTTPS with HSTS header. TLS 1.0/1.1 connections rejected during handshake.",
        "priority": "High",
        "type": "Negative"
    },
    {
        "tc_id": "TC_SEC_014",
        "title": "Verify database backup point-in-time recovery meeting RPO < 1 hour and RTO < 4 hours",
        "preconditions": "Disaster recovery drill in staging environment.",
        "steps": "1. Trigger simulated database failure.\n2. Restore from continuous WAL backup to point-in-time 30 minutes prior.\n3. Measure elapsed restoration time.",
        "test_data": 'Point-in-time recovery target: T - 30 minutes',
        "expected_result": "Database restored to exact specified point within < 2 hours (well within RTO of 4 hours). Zero data loss for transactions older than 1 hour (RPO < 1 hour).",
        "priority": "High",
        "type": "Boundary"
    }
]

print(f"Total Enterprise Test Cases: {len(test_cases)}")

# 1. Generate BIFF8 .xls file using xlwt
wb_xls = xlwt.Workbook(encoding='utf-8')
ws_xls = wb_xls.add_sheet('BasicpromptTestcases')

header_font = xlwt.Font()
header_font.name = 'Calibri'
header_font.bold = True
header_font.colour_index = 1  # white

header_pattern = xlwt.Pattern()
header_pattern.pattern = xlwt.Pattern.SOLID_PATTERN
header_pattern.pattern_fore_colour = 30  # deep teal/blue

header_style = xlwt.XFStyle()
header_style.font = header_font
header_style.pattern = header_pattern
header_style.alignment.wrap = 1
header_style.alignment.vert = xlwt.Alignment.VERT_CENTER

cell_style = xlwt.XFStyle()
cell_style.font.name = 'Calibri'
cell_style.alignment.wrap = 1
cell_style.alignment.vert = xlwt.Alignment.VERT_TOP

columns = [
    ("TC ID", 4000),
    ("Title", 9500),
    ("Preconditions", 8500),
    ("Steps", 11500),
    ("Test Data", 8500),
    ("Expected Result", 11500),
    ("Priority (High/Med/Low)", 5000),
    ("Type (Positive/Negative/Boundary)", 6000)
]

for col_idx, (col_name, col_width) in enumerate(columns):
    ws_xls.write(0, col_idx, col_name, header_style)
    ws_xls.col(col_idx).width = col_width

for row_idx, tc in enumerate(test_cases, start=1):
    ws_xls.write(row_idx, 0, tc["tc_id"], cell_style)
    ws_xls.write(row_idx, 1, tc["title"], cell_style)
    ws_xls.write(row_idx, 2, tc["preconditions"], cell_style)
    ws_xls.write(row_idx, 3, tc["steps"], cell_style)
    ws_xls.write(row_idx, 4, tc["test_data"], cell_style)
    ws_xls.write(row_idx, 5, tc["expected_result"], cell_style)
    ws_xls.write(row_idx, 6, tc["priority"], cell_style)
    ws_xls.write(row_idx, 7, tc["type"], cell_style)

xls_path = r"d:\Project-Practice\AI\PromptEngineering\TestcaseGenerationFromRequirements\Output\BasicpromptTestcases.xls"
wb_xls.save(xls_path)
print(f"Successfully generated: {xls_path}")

# 2. Generate openpyxl .xlsx file with formatting
wb_xlsx = openpyxl.Workbook()
ws_xlsx = wb_xlsx.active
ws_xlsx.title = "BasicpromptTestcases"

header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
header_font_xlsx = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)
header_border = Border(
    left=Side(style='thin', color='000000'),
    right=Side(style='thin', color='000000'),
    top=Side(style='thin', color='000000'),
    bottom=Side(style='medium', color='000000')
)

headers = [c[0] for c in columns]
ws_xlsx.append(headers)

for col_num in range(1, len(headers) + 1):
    cell = ws_xlsx.cell(row=1, column=col_num)
    cell.fill = header_fill
    cell.font = header_font_xlsx
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = header_border

ws_xlsx.row_dimensions[1].height = 28

for tc in test_cases:
    row_data = [
        tc["tc_id"],
        tc["title"],
        tc["preconditions"],
        tc["steps"],
        tc["test_data"],
        tc["expected_result"],
        tc["priority"],
        tc["type"]
    ]
    ws_xlsx.append(row_data)

for row_num in range(2, len(test_cases) + 2):
    ws_xlsx.row_dimensions[row_num].height = 68
    for col_num in range(1, len(headers) + 1):
        cell = ws_xlsx.cell(row=row_num, column=col_num)
        cell.font = Font(name="Calibri", size=10)
        cell.border = thin_border
        
        if col_num in (1, 7, 8):
            cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            
        val = str(cell.value)
        if col_num == 7:
            if val == "High":
                cell.font = Font(name="Calibri", size=10, bold=True, color="9C0006")
                cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            elif val == "Med":
                cell.font = Font(name="Calibri", size=10, bold=True, color="9C6500")
                cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
            elif val == "Low":
                cell.font = Font(name="Calibri", size=10, color="006100")
                cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        elif col_num == 8:
            if val == "Positive":
                cell.font = Font(name="Calibri", size=10, color="006100")
            elif val == "Negative":
                cell.font = Font(name="Calibri", size=10, color="9C0006")
            elif val == "Boundary":
                cell.font = Font(name="Calibri", size=10, color="002060")

col_widths = {
    1: 16,  # TC ID
    2: 36,  # Title
    3: 32,  # Preconditions
    4: 45,  # Steps
    5: 35,  # Test Data
    6: 45,  # Expected Result
    7: 15,  # Priority
    8: 18   # Type
}
for col_num, width in col_widths.items():
    ws_xlsx.column_dimensions[get_column_letter(col_num)].width = width

ws_xlsx.freeze_panes = "A2"

xlsx_path = r"d:\Project-Practice\AI\PromptEngineering\TestcaseGenerationFromRequirements\Output\BasicpromptTestcases.xlsx"
wb_xlsx.save(xlsx_path)
print(f"Successfully generated: {xlsx_path}")
