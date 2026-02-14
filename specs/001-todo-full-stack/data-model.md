# Data Model: Todo App Full-Stack Web Application

## Entity: User

**Fields**:
- id (UUID/Integer): Primary key, auto-generated
- email (String): Unique, required, validated as email format
- password_hash (String): Required, hashed using secure algorithm
- created_at (DateTime): Auto-populated timestamp
- updated_at (DateTime): Auto-populated timestamp, updated on changes
- is_active (Boolean): Default true

**Relationships**:
- One-to-Many: User → Tasks (user.tasks)

**Validation Rules**:
- Email must be unique across all users
- Email must match standard email format
- Password must meet security requirements (at least 8 characters with uppercase, lowercase, number, and special character)
- Email cannot be changed after registration

**State Transitions**:
- Active → Inactive (account deactivation)

## Entity: Task

**Fields**:
- id (UUID/Integer): Primary key, auto-generated
- title (String): Required, max length 200 characters
- description (Text): Optional, max length 1000 characters
- status (Enum): Values ['pending', 'in-progress', 'completed'], default 'pending'
- priority (Enum): Values ['low', 'medium', 'high'], default 'medium'
- due_date (DateTime): Optional
- created_at (DateTime): Auto-populated timestamp
- updated_at (DateTime): Auto-populated timestamp, updated on changes
- completed_at (DateTime): Populated when status changes to 'completed'
- user_id (UUID/Integer): Foreign key to User entity

**Relationships**:
- Many-to-One: Task → User (task.user)
- One-to-Many: Task → TaskHistory (optional, for tracking changes)

**Validation Rules**:
- Title is required and cannot be empty
- Title must be less than 200 characters
- Description must be less than 1000 characters if provided
- Status must be one of the allowed enum values
- Priority must be one of the allowed enum values
- Due date must be in the future if provided
- Task can only be accessed by the owning user
- Task is permanently deleted immediately when user deletes it

**State Transitions**:
- pending → in-progress (when user starts working on task)
- in-progress → pending (when user pauses task)
- in-progress → completed (when user finishes task)
- completed → in-progress (when user reopens completed task)
- active → deleted (when user deletes task, immediate permanent removal)

## Entity: RefreshToken

**Fields**:
- id (UUID/Integer): Primary key, auto-generated
- token_hash (String): Hashed refresh token value
- user_id (UUID/Integer): Associated user
- expires_at (DateTime): Token expiration time (7 days from creation)
- revoked_at (DateTime): Time token was revoked (null if active)
- created_at (DateTime): Token creation time
- last_used_at (DateTime): Last time token was used (for rotation)

**Relationships**:
- Many-to-One: RefreshToken → User (refresh_token.user)

**Validation Rules**:
- Token hash must be a valid SHA-256 hash
- Token must not be expired
- Token must not be revoked
- Token must be associated with a valid user

**State Transitions**:
- Active → Revoked (when user logs out or token is rotated)
- Active → Expired (when token reaches expiration time)

## Entity: Authentication Session (Conceptual)

**Fields**:
- token (String): JWT token string (1-hour validity)
- user_id (UUID/Integer): Associated user
- expires_at (DateTime): Token expiration time (1 hour from creation)
- created_at (DateTime): Session creation time
- last_accessed_at (DateTime): Last time token was used

**Relationships**:
- Many-to-One: Authentication Session → User

**Validation Rules**:
- Token must be valid JWT format
- Session must not be expired
- Token must be associated with a valid user

**State Transitions**:
- Active → Expired (when token expires)
- Active → Revoked (when user logs out)

## Indexes

**User Entity**:
- UNIQUE INDEX on email field for fast lookups and uniqueness enforcement

**Task Entity**:
- INDEX on user_id for efficient retrieval of user-specific tasks
- INDEX on status for filtering operations
- INDEX on priority for sorting operations
- INDEX on due_date for deadline-based queries
- INDEX on created_at for chronological ordering

**RefreshToken Entity**:
- INDEX on user_id for efficient user token lookup
- INDEX on expires_at for cleanup operations
- INDEX on revoked_at for active token queries

## Constraints

1. **Referential Integrity**:
   - Task.user_id must reference a valid User.id
   - RefreshToken.user_id must reference a valid User.id
   - Prevents orphaned tasks and tokens

2. **Data Validation**:
   - Email format validation on User.email
   - Password complexity validation (8+ chars with upper/lower/num/special)
   - Enum value validation for Task.status and Task.priority
   - Required field validation for non-nullable fields

3. **Business Logic**:
   - Tasks can only be modified by their owner
   - Completed tasks have a completed_at timestamp
   - Created_at timestamps cannot be modified after record creation
   - Refresh tokens are hashed and rotated on each use
   - Soft-deleted tasks are retained for 30 days before permanent removal

## Access Patterns

1. **User Authentication**:
   - Query by email for login verification
   - Verify password hash
   - Validate refresh tokens by hash lookup

2. **Task Retrieval**:
   - Retrieve all active tasks for a specific user
   - Filter tasks by status, priority, or due date
   - Sort tasks by creation date, due date, or priority
   - Include/exclude soft-deleted tasks based on context

3. **Task Modification**:
   - Update specific task by ID and user ID
   - Change task status and update completed_at if applicable

4. **Rate Limiting**:
   - Track requests by IP address with timestamp
   - Limit to 100 requests per hour per IP

## Performance Considerations

1. **Query Optimization**:
   - Use indexed fields in WHERE clauses
   - Limit result sets with pagination for large datasets
   - Use efficient JOIN operations between User and Task
   - Filter out soft-deleted records by default

2. **Connection Management**:
   - Implement connection pooling for database operations
   - Close connections properly to prevent leaks
   - Use asynchronous operations where possible

3. **Caching Strategy**:
   - Cache frequently accessed user data
   - Invalidate cache on user data updates
   - Consider caching for filtered/sorted task lists
   - Cache rate limiting counters by IP address

4. **Security Considerations**:
   - Refresh tokens stored as hashes for security
   - Rate limiting to prevent brute force attacks
   - Soft deletion to prevent accidental data loss