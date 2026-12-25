import app.models
from app.database.base import Base

print("SQLAlchemy Models Registered!")
print("Total tables:", len(Base.metadata.tables))

for table_name in sorted(Base.metadata.tables):
    print("-", table_name)