"""Demo corpus for the knowledge assistant: 32 short internal documents and a golden set.

The documents describe a fictional software company's policies, product docs and
FAQs. They exist so the UI can be explored without a backend; replace them with
your real corpus by connecting your API.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DemoChunk:
    section: str
    text: str
    page: int | None = None


@dataclass(frozen=True)
class DemoDoc:
    doc_id: str
    title: str
    source: str
    doc_type: str
    product: str
    version: str
    chunks: tuple[DemoChunk, ...]
    pages: int | None = None


@dataclass(frozen=True)
class GoldenCase:
    case_id: str
    question: str
    category: str  # in_corpus | out_of_corpus | follow_up
    expected_doc_ids: tuple[str, ...] = ()
    prior_question: str | None = None
    notes: str | None = None
    tags: tuple[str, ...] = field(default=())


COMPANY = "Company-wide"
API = "Platform API"
MOBILE = "Mobile App"
CONSOLE = "Admin Console"


def _c(section: str, text: str, page: int | None = None) -> DemoChunk:
    return DemoChunk(section=section, text=" ".join(text.split()), page=page)


DOCUMENTS: tuple[DemoDoc, ...] = (
    # ---------------------------------------------------------------- policies
    DemoDoc(
        "pol-annual-leave",
        "Annual Leave Policy",
        "policies/annual-leave-policy.pdf",
        "pdf",
        COMPANY,
        "2026",
        pages=6,
        chunks=(
            _c(
                "2. Entitlement",
                """Full-time employees accrue 24 days of paid annual leave per
               calendar year, credited at 2 days per month. Part-time employees accrue leave pro rata
               to their contracted hours. Contractors and interns are not eligible for paid annual
               leave; their time off is governed by their individual agreements.""",
                2,
            ),
            _c(
                "4. Carry-over",
                """Up to 5 unused annual leave days can be carried over into the
               next calendar year. Carried-over days must be used by 31 March or they lapse. Leave
               beyond the carry-over limit is not paid out, except where local law requires it.""",
                4,
            ),
            _c(
                "5. Requesting leave",
                """Submit leave requests in the HR portal at least 10 working
               days in advance for absences longer than 3 days. Your manager approves or declines the
               request within 3 working days. Emergency leave can be recorded retrospectively within
               2 working days of returning.""",
                5,
            ),
        ),
    ),
    DemoDoc(
        "pol-remote-work",
        "Remote Work Policy",
        "policies/remote-work-policy.pdf",
        "pdf",
        COMPANY,
        "2026",
        pages=5,
        chunks=(
            _c(
                "2. Eligibility",
                """Employees who have completed their probation period may work
               remotely up to 3 days per week with manager approval. Roles that require on-site
               equipment, such as lab and facilities roles, are excluded. Fully remote arrangements
               need approval from the department head and HR.""",
                2,
            ),
            _c(
                "3. Core hours and equipment",
                """Remote employees must be reachable during core
               hours of 10:00 to 16:00 local time. The company provides a laptop, a monitor and a
               one-time home office allowance of 300 USD. Company devices must connect through the
               corporate VPN when accessing internal systems.""",
                3,
            ),
        ),
    ),
    DemoDoc(
        "pol-expenses",
        "Travel and Expense Policy",
        "policies/travel-and-expense-policy.pdf",
        "pdf",
        COMPANY,
        "2026",
        pages=8,
        chunks=(
            _c(
                "3. Per diem",
                """Domestic travel has a meal per diem of 60 USD per day and
               international travel a per diem of 90 USD per day. Per diems cover meals and
               incidental costs; alcohol is not reimbursable. Hotel bookings must use the corporate
               travel portal unless the portal has no availability.""",
                3,
            ),
            _c(
                "5. Receipts and approval",
                """Submit expense claims within 30 days of incurring the
               cost, with itemised receipts for every item above 25 USD. Claims up to 1,000 USD need
               manager approval; claims above 1,000 USD also need finance approval. Approved claims
               are reimbursed in the next monthly payroll run.""",
                5,
            ),
        ),
    ),
    DemoDoc(
        "pol-infosec",
        "Information Security Policy",
        "policies/information-security-policy.pdf",
        "pdf",
        COMPANY,
        "2026",
        pages=10,
        chunks=(
            _c(
                "3. Passwords and MFA",
                """Passwords must be at least 14 characters long and must
               not be reused across systems. Multi-factor authentication is mandatory for email,
               VPN, source control and the admin console. Use the company password manager to
               generate and store credentials.""",
                3,
            ),
            _c(
                "6. Devices",
                """All laptops must have full-disk encryption, automatic screen lock
               after 5 minutes and current security patches. Personal devices may access email only
               through the managed mobile app. Lost or stolen devices must be reported to the
               security team within 1 hour.""",
                6,
            ),
            _c(
                "8. Reporting incidents",
                """Report suspected phishing, malware or data exposure
               immediately in the security help channel or to the IT helpdesk. Do not try to
               investigate or clean up a suspected compromise yourself. The security team
               acknowledges reports within 15 minutes during business hours.""",
                8,
            ),
        ),
    ),
    DemoDoc(
        "pol-data-retention",
        "Data Retention Policy",
        "policies/data-retention-policy.pdf",
        "pdf",
        COMPANY,
        "2025",
        pages=7,
        chunks=(
            _c(
                "2. Retention periods",
                """Customer account data is retained for the life of the
               contract plus 90 days. Application logs are kept for 30 days and security audit logs
               for 1 year. Financial records are retained for 7 years to meet tax and audit
               requirements.""",
                2,
            ),
            _c(
                "4. Deletion requests",
                """Customer deletion requests are completed within 30 days
               of verification. Backups containing deleted data expire on their normal 35-day
               rotation and are not restored except for disaster recovery. The data protection
               officer signs off every completed deletion request.""",
                4,
            ),
        ),
    ),
    DemoDoc(
        "pol-acceptable-use",
        "Acceptable Use Policy",
        "policies/acceptable-use.md",
        "md",
        COMPANY,
        "2025",
        chunks=(
            _c(
                "Prohibited uses",
                """Company systems must not be used to store pirated software,
               mine cryptocurrency or run personal commercial projects. Uploading customer data to
               unapproved AI tools or personal cloud storage is prohibited. Limited personal use of
               email and the internet is allowed if it does not affect work.""",
            ),
        ),
    ),
    DemoDoc(
        "pol-conduct",
        "Code of Conduct",
        "policies/code-of-conduct.pdf",
        "pdf",
        COMPANY,
        "2025",
        pages=12,
        chunks=(
            _c(
                "4. Gifts and hospitality",
                """Employees may accept gifts or hospitality worth up to
               50 USD per person per year from a business partner. Anything above that value must be
               declared to compliance within 5 working days. Cash and cash-equivalent gifts must
               never be accepted.""",
                6,
            ),
            _c(
                "7. Speaking up",
                """Concerns about misconduct can be raised with your manager, HR or
               the anonymous ethics hotline. Retaliation against anyone who raises a concern in good
               faith is a disciplinary offence.""",
                9,
            ),
        ),
    ),
    DemoDoc(
        "pol-parental-leave",
        "Parental Leave Policy",
        "policies/parental-leave-policy.pdf",
        "pdf",
        COMPANY,
        "2026",
        pages=4,
        chunks=(
            _c(
                "2. Entitlement",
                """Birth parents receive 26 weeks of fully paid parental leave and
               non-birth parents receive 12 weeks of fully paid parental leave. Adoptive parents
               receive the same leave as non-birth parents, starting from the placement date.
               Parental leave can be taken in up to three blocks within 12 months of the birth or
               placement.""",
                2,
            ),
        ),
    ),
    DemoDoc(
        "pol-learning",
        "Learning and Development Policy",
        "policies/learning-and-development.md",
        "md",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Learning budget",
                """Each employee has an annual learning budget of 1,200 USD for
               courses, certifications and conferences. Requests above 500 USD need manager approval
               before booking. Unused learning budget does not roll over to the next year.""",
            ),
        ),
    ),
    DemoDoc(
        "run-incident",
        "Incident Response Runbook",
        "runbooks/incident-response.md",
        "md",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Severity levels",
                """SEV1 means a full outage or data loss affecting customers;
               SEV2 means a major feature is degraded for many customers; SEV3 covers minor issues
               with a workaround. SEV1 and SEV2 incidents page the on-call engineer immediately,
               around the clock.""",
            ),
            _c(
                "Communication and postmortems",
                """For SEV1 incidents, the incident commander
               posts the first status page update within 15 minutes and updates it every 30 minutes
               until resolution. A blameless postmortem is due within 5 working days of resolving
               any SEV1 or SEV2 incident.""",
            ),
        ),
    ),
    DemoDoc(
        "hr-onboarding",
        "New Joiner Onboarding Checklist",
        "hr/onboarding-checklist.md",
        "md",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "First week",
                """In your first week, complete security awareness training, set up
               multi-factor authentication and sign the acceptable use policy. Your manager
               schedules a 30-60-90 day plan review. Laptops are shipped to remote joiners 5 working
               days before the start date.""",
            ),
        ),
    ),
    DemoDoc(
        "pol-procurement",
        "Procurement Policy",
        "policies/procurement-policy.pdf",
        "pdf",
        COMPANY,
        "2025",
        pages=6,
        chunks=(
            _c(
                "3. Purchase approvals",
                """Purchases up to 5,000 USD can be approved by a
               budget-holding manager. Purchases between 5,000 and 50,000 USD need three quotes and
               finance approval. Anything above 50,000 USD requires a formal tender and sign-off from
               the CFO.""",
                3,
            ),
        ),
    ),
    # ----------------------------------------------------------- product docs
    DemoDoc(
        "api-v3-auth",
        "Platform API v3: Authentication",
        "docs/api/v3/authentication.md",
        "md",
        API,
        "v3",
        chunks=(
            _c(
                "API keys",
                """Every request to the v3 API must include a bearer token in the
               Authorization header. Create API keys in the admin console under Settings, API keys;
               each key is scoped to one workspace. Keys can be restricted to read-only scopes.""",
            ),
            _c(
                "Token expiry",
                """OAuth access tokens expire after 60 minutes and refresh tokens
               after 30 days. Use the refresh token endpoint to obtain a new access token without
               asking the user to sign in again. Revoked keys stop working within 60 seconds.""",
            ),
        ),
    ),
    DemoDoc(
        "api-v3-rate-limits",
        "Platform API v3: Rate limits",
        "docs/api/v3/rate-limits.md",
        "md",
        API,
        "v3",
        chunks=(
            _c(
                "Limits",
                """The v3 API allows 600 requests per minute per workspace, with bursts of
               up to 100 requests per second. Bulk endpoints count as 5 requests each. Enterprise
               plans can request a higher rate limit through their account manager.""",
            ),
            _c(
                "Handling 429 responses",
                """When you exceed the rate limit, the v3 API returns HTTP
               429 with a Retry-After header giving the number of seconds to wait. Clients should
               back off exponentially and retry after the indicated time. The X-RateLimit-Remaining
               header shows how many requests are left in the current window.""",
            ),
        ),
    ),
    DemoDoc(
        "api-v3-webhooks",
        "Platform API v3: Webhooks",
        "docs/api/v3/webhooks.md",
        "md",
        API,
        "v3",
        chunks=(
            _c(
                "Signature verification",
                """Every webhook includes an X-Signature header
               containing an HMAC-SHA256 signature of the raw request body, computed with your
               webhook signing secret. Verify webhook signatures with a constant-time comparison and
               reject requests older than 5 minutes to prevent replay attacks.""",
            ),
            _c(
                "Retries",
                """Failed webhook deliveries are retried up to 8 times over 24 hours with
               exponential backoff. A delivery counts as failed if your endpoint does not return a
               2xx status within 10 seconds. Webhooks are disabled automatically after 3 consecutive
               days of failures.""",
            ),
        ),
    ),
    DemoDoc(
        "api-v3-errors",
        "Platform API v3: Pagination and errors",
        "docs/api/v3/pagination-and-errors.html",
        "html",
        API,
        "v3",
        chunks=(
            _c(
                "Pagination",
                """List endpoints use cursor-based pagination. Pass the next_cursor
               value from a response as the cursor parameter to fetch the next page; page size
               defaults to 50 and can be raised to 200 with the limit parameter.""",
            ),
            _c(
                "Error format",
                """Errors return a JSON body with code, message and request_id
               fields. Include the request_id when contacting support. Validation errors use HTTP
               422 and list each invalid field in an errors array.""",
            ),
        ),
    ),
    DemoDoc(
        "api-v2-auth",
        "Platform API v2: Authentication",
        "docs/api/v2/authentication.md",
        "md",
        API,
        "v2",
        chunks=(
            _c(
                "API keys (legacy)",
                """The v2 API authenticates with a static API key sent in the
               X-Api-Key header. v2 keys do not expire but can be rotated in the admin console. OAuth
               is not supported in v2; use v3 for delegated user access.""",
            ),
        ),
    ),
    DemoDoc(
        "api-v2-rate-limits",
        "Platform API v2: Rate limits",
        "docs/api/v2/rate-limits.md",
        "md",
        API,
        "v2",
        chunks=(
            _c(
                "Limits",
                """The v2 API allows 300 requests per minute per API key, with no burst
               allowance. Requests over the rate limit receive HTTP 429 without a Retry-After header,
               so clients should wait a full minute before retrying. The v2 API reaches end of life
               on 30 June 2027.""",
            ),
        ),
    ),
    DemoDoc(
        "api-migration",
        "Migrating from API v2 to v3",
        "docs/api/migration-v2-to-v3.html",
        "html",
        API,
        "v3",
        chunks=(
            _c(
                "What changes",
                """Moving from v2 to v3 replaces static X-Api-Key authentication with
               bearer tokens, doubles the rate limit to 600 requests per minute and switches list
               endpoints from offset to cursor pagination. Response field names change from
               camelCase to snake_case.""",
            ),
            _c(
                "Timeline",
                """v2 and v3 run side by side until v2 reaches end of life on 30 June
               2027. After that date, v2 requests return HTTP 410 Gone. Most teams complete the
               migration in two to four weeks.""",
            ),
        ),
    ),
    DemoDoc(
        "mobile-release-1-8",
        "Mobile App 1.8 release notes",
        "docs/mobile/release-notes-1-8.html",
        "html",
        MOBILE,
        "1.8",
        chunks=(
            _c(
                "What's new",
                """Version 1.8 of the mobile app adds offline mode for field reports,
               biometric sign-in on supported devices and a redesigned task list. It requires iOS 16
               or Android 11 and later.""",
            ),
            _c(
                "Fixed issues",
                """Version 1.8 fixes push notifications arriving twice, photo uploads
               failing on slow networks and the date picker ignoring the device locale.""",
            ),
        ),
    ),
    DemoDoc(
        "mobile-offline",
        "Mobile App: Offline mode",
        "docs/mobile/offline-mode.md",
        "md",
        MOBILE,
        "1.8",
        chunks=(
            _c(
                "How offline mode works",
                """In offline mode, the mobile app stores up to 500 field
               reports on the device and syncs them automatically when a connection returns. Data
               stored offline is encrypted with the device keychain. Attachments larger than 25 MB
               wait for a Wi-Fi connection before uploading.""",
            ),
        ),
    ),
    DemoDoc(
        "console-roles",
        "Admin Console: User roles and permissions",
        "docs/console/roles.html",
        "html",
        CONSOLE,
        "2026.4",
        chunks=(
            _c(
                "Roles",
                """The admin console has four roles: Owner, Admin, Editor and Viewer. Only
               Owners can manage billing and delete the workspace. Admins can invite users, manage
               API keys and configure single sign-on; Editors can change content but not settings;
               Viewers have read-only access.""",
            ),
        ),
    ),
    DemoDoc(
        "console-sso",
        "Admin Console: Single sign-on",
        "docs/console/single-sign-on.html",
        "html",
        CONSOLE,
        "2026.4",
        chunks=(
            _c(
                "SAML setup",
                """Single sign-on supports any SAML 2.0 identity provider. Upload your
               identity provider's metadata XML under Settings, Security, then test the connection
               before enforcing SSO. Single sign-on is available on the Business and Enterprise
               plans.""",
            ),
            _c(
                "User provisioning",
                """SCIM provisioning creates, updates and deactivates users
               automatically from your identity provider. Deactivated users lose access immediately,
               and their content is reassigned to the workspace Owner after 30 days.""",
            ),
        ),
    ),
    DemoDoc(
        "console-audit",
        "Admin Console: Audit logs",
        "docs/console/audit-logs.md",
        "md",
        CONSOLE,
        "2026.4",
        chunks=(
            _c(
                "Audit logs",
                """Audit logs record sign-ins, permission changes, API key events and
               data exports. Audit logs are searchable in the admin console for 1 year and can be
               exported as CSV or streamed to a SIEM through the audit log API.""",
            ),
        ),
    ),
    DemoDoc(
        "legal-sla",
        "Service Level Agreement",
        "legal/service-level-agreement.pdf",
        "pdf",
        API,
        "2026",
        pages=9,
        chunks=(
            _c(
                "2. Uptime commitment",
                """We commit to 99.9% monthly uptime for the platform API and
               admin console, excluding scheduled maintenance announced at least 72 hours in
               advance.""",
                2,
            ),
            _c(
                "4. Service credits",
                """If monthly uptime falls below 99.9%, customers receive a
               service credit of 10% of the monthly fee; if uptime falls below 99.0%, the service
               credit is 25%. Credits must be claimed within 30 days of the end of the affected
               month.""",
                4,
            ),
        ),
    ),
    DemoDoc(
        "sales-pricing",
        "Pricing and plans",
        "sales/pricing-and-plans.html",
        "html",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Plans",
                """The Starter plan costs 12 USD per user per month and includes up to 10
               users. The Business plan costs 29 USD per user per month and adds single sign-on and
               audit logs. Enterprise pricing is quoted per contract and includes a dedicated account
               manager and custom rate limits.""",
            ),
            _c(
                "Billing cycles",
                """Plans are billed monthly or annually; annual billing gives a 15%
               discount. Adding users mid-cycle is charged pro rata on the next invoice.""",
            ),
        ),
    ),
    # ------------------------------------------------------------------- FAQs
    DemoDoc(
        "faq-billing",
        "Support FAQ: Accounts and billing",
        "faq/accounts-and-billing.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Invoices and refunds",
                """Invoices are emailed to the billing contact on the first
               working day of each month and are also available under Settings, Billing. To change
               the billing contact, an Owner updates it in the same screen. Refunds for annual plans
               are pro rata for unused full months.""",
            ),
        ),
    ),
    DemoDoc(
        "faq-login",
        "Support FAQ: Passwords and sign-in",
        "faq/passwords-and-sign-in.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Password reset",
                """To reset your password, choose Forgot password on the sign-in
               page; the password reset link is valid for 30 minutes. After 5 failed sign-in
               attempts, the account is locked for 15 minutes. If your workspace uses SSO, reset
               your password with your identity provider instead.""",
            ),
        ),
    ),
    DemoDoc(
        "faq-export",
        "Support FAQ: Exporting data",
        "faq/exporting-data.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Data exports",
                """Owners and Admins can export workspace data as CSV or JSON from
               Settings, Data export. Exports of up to 1 GB are ready within an hour; larger exports
               are emailed as a download link that expires after 7 days.""",
            ),
        ),
    ),
    DemoDoc(
        "sup-escalation",
        "Support escalation matrix",
        "support/escalation-matrix.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Response times",
                """Tier 1 support responds to new tickets within 4 business hours.
               Urgent issues affecting production are escalated to Tier 2 within 1 hour and to the
               engineering on-call if unresolved after 4 hours. Enterprise customers get a 1-hour
               first response target, around the clock.""",
            ),
        ),
    ),
    DemoDoc(
        "hr-holidays",
        "Holiday calendar 2026",
        "hr/holiday-calendar-2026.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "Public holidays",
                """The company observes 12 public holidays in 2026, published in
               the HR portal for each office location. If a public holiday falls on a weekend, the
               following Monday is a day off. Employees may swap up to 2 public holidays for other
               cultural or religious days.""",
            ),
        ),
    ),
    DemoDoc(
        "it-helpdesk",
        "IT helpdesk FAQ",
        "it/helpdesk-faq.txt",
        "txt",
        COMPANY,
        "2026",
        chunks=(
            _c(
                "VPN and laptops",
                """Install the VPN client from the self-service portal and sign in
               with your company account and MFA. Laptop replacements are issued every 3 years, or
               sooner if the device fails. For hardware faults, raise a helpdesk ticket and you will
               receive a loaner laptop within 1 working day.""",
            ),
        ),
    ),
)


GOLDEN_SET: tuple[GoldenCase, ...] = (
    GoldenCase(
        "q01",
        "How many days of annual leave do full-time employees get?",
        "in_corpus",
        ("pol-annual-leave",),
    ),
    GoldenCase(
        "q02", "How many unused leave days can I carry over?", "in_corpus", ("pol-annual-leave",)
    ),
    GoldenCase(
        "q03", "How many days a week can I work remotely?", "in_corpus", ("pol-remote-work",)
    ),
    GoldenCase(
        "q04", "What is the meal per diem for international travel?", "in_corpus", ("pol-expenses",)
    ),
    GoldenCase(
        "q05", "When do expense claims need finance approval?", "in_corpus", ("pol-expenses",)
    ),
    GoldenCase("q06", "How long must passwords be?", "in_corpus", ("pol-infosec",)),
    GoldenCase("q07", "How quickly must I report a lost laptop?", "in_corpus", ("pol-infosec",)),
    GoldenCase(
        "q08", "How long are application logs retained?", "in_corpus", ("pol-data-retention",)
    ),
    GoldenCase(
        "q09",
        "What is the limit for accepting gifts from business partners?",
        "in_corpus",
        ("pol-conduct",),
    ),
    GoldenCase(
        "q10",
        "How much parental leave do non-birth parents get?",
        "in_corpus",
        ("pol-parental-leave",),
    ),
    GoldenCase("q11", "What is the annual learning budget?", "in_corpus", ("pol-learning",)),
    GoldenCase(
        "q12", "When is a postmortem due after a SEV1 incident?", "in_corpus", ("run-incident",)
    ),
    GoldenCase(
        "q13", "How long do OAuth access tokens last in API v3?", "in_corpus", ("api-v3-auth",)
    ),
    GoldenCase(
        "q14",
        "What is the rate limit for the v3 API?",
        "in_corpus",
        ("api-v3-rate-limits", "api-migration"),
    ),
    GoldenCase("q15", "How do I verify webhook signatures?", "in_corpus", ("api-v3-webhooks",)),
    GoldenCase(
        "q16",
        "When does the v2 API reach end of life?",
        "in_corpus",
        ("api-v2-rate-limits", "api-migration"),
    ),
    GoldenCase(
        "q17",
        "How many field reports can the mobile app store offline?",
        "in_corpus",
        ("mobile-offline",),
    ),
    GoldenCase(
        "q18",
        "Which role can manage billing in the admin console?",
        "in_corpus",
        ("console-roles",),
    ),
    GoldenCase(
        "q19",
        "What service credit applies if uptime drops below 99.0%?",
        "in_corpus",
        ("legal-sla",),
    ),
    GoldenCase("q20", "How long is a password reset link valid?", "in_corpus", ("faq-login",)),
    GoldenCase(
        "q21",
        "And for v2?",
        "follow_up",
        ("api-v2-rate-limits",),
        prior_question="What is the rate limit for the v3 API?",
        notes="Follow-up must inherit 'rate limit' from the previous turn.",
    ),
    GoldenCase(
        "q22",
        "What about contractors?",
        "follow_up",
        ("pol-annual-leave",),
        prior_question="How many days of annual leave do full-time employees get?",
        notes="Follow-up must inherit 'annual leave' from the previous turn.",
    ),
    GoldenCase("q23", "What's the weather in Paris today?", "out_of_corpus"),
    GoldenCase("q24", "Who won the last cricket world cup?", "out_of_corpus"),
    GoldenCase("q25", "How do I bake sourdough bread?", "out_of_corpus"),
    GoldenCase("q26", "What is the company's current share price?", "out_of_corpus"),
    # Paraphrases use different words from the source. Lexical retrieval struggles with
    # them, which is what embeddings are for: expect your real backend to do better.
    GoldenCase(
        "q27",
        "Can I get reimbursed for wine at a client dinner?",
        "in_corpus",
        ("pol-expenses",),
        notes="Paraphrase: the policy says 'alcohol', not 'wine'.",
    ),
    GoldenCase(
        "q28",
        "What happens to vacation days I don't use?",
        "in_corpus",
        ("pol-annual-leave",),
        notes="Paraphrase: the policy says 'annual leave' and 'unused'.",
    ),
    GoldenCase(
        "q29",
        "Is there money for a home desk setup?",
        "in_corpus",
        ("pol-remote-work",),
        notes="Paraphrase: the policy says 'home office allowance'.",
    ),
    GoldenCase(
        "q30",
        "Can I paste customer data into an AI chatbot?",
        "in_corpus",
        ("pol-acceptable-use",),
        notes="Paraphrase of 'unapproved AI tools'.",
    ),
    GoldenCase(
        "q31",
        "My laptop broke, what now?",
        "in_corpus",
        ("it-helpdesk",),
        notes="Paraphrase of 'hardware faults'.",
    ),
)
