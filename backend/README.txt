AgentScope SQLAlchemy model files

Copy the app/ directory into your existing backend/ directory, merging with your existing app/ directory.
Do not overwrite your existing core/config.py or database/session.py.

These models map the 12 existing PostgreSQL tables defined in your schema.sql.
They do not create or alter database tables.

Important:
- Keep your existing DATABASE_URL in backend/.env.
- The URL should start with postgresql+psycopg:// because this project uses Psycopg 3.
- Do NOT call Base.metadata.create_all() against the already-created Supabase schema.
- The PostgreSQL CHECK constraints and indexes remain defined in the database; this mapping mirrors columns, types, defaults, foreign keys and unique constraints.
- AgentSession is the Python class name for the table named "sessions", avoiding confusion with sqlalchemy.orm.Session.
- These files use Python 3.10+ syntax.
