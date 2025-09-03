"""
Database schema and initialization module for Operations Insights Database.
"""

import logging
from langchain_community.utilities import SQLDatabase
from typing import Optional

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database operations and schema initialization."""
    
    def __init__(self, database_url: str):
        """Initialize database manager with connection URL."""
        self.database_url = database_url
        self.db: Optional[SQLDatabase] = None
        
    def initialize(self) -> SQLDatabase:
        """Initialize database connection and create schema if needed."""
        try:
            logger.info(f"Initializing database with URL: {self.database_url}")
            self.db = SQLDatabase.from_uri(self.database_url)
            logger.info("Database connection established")
            
            # Check if tables exist, if not create them
            existing_tables = self.db.get_usable_table_names()
            logger.debug(f"Existing tables found: {existing_tables}")
            
            if not self._tables_exist():
                logger.info("Required tables not found. Creating schema...")
                self._create_schema()
                self._insert_dummy_data()
                logger.info("Database schema created and populated with dummy data")
                
                # Verify tables were created
                new_tables = self.db.get_usable_table_names()
                logger.info(f"Tables after creation: {new_tables}")
            else:
                logger.info("Database tables already exist")
                
            return self.db
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}", exc_info=True)
            raise
    
    def _tables_exist(self) -> bool:
        """Check if required tables exist in the database."""
        try:
            tables = self.db.get_usable_table_names()
            logger.debug(f"Current database tables: {tables}")
            required_tables = {'Department', 'Workflow', 'AuditLog', 'RoutingGap', 'FollowUpAction'}
            missing_tables = required_tables - set(tables)
            if missing_tables:
                logger.debug(f"Missing required tables: {missing_tables}")
                return False
            logger.debug("All required tables exist")
            return True
        except Exception as e:
            logger.error(f"Error checking table existence: {e}", exc_info=True)
            return False
    
    def _create_schema(self):
        """Create the complete database schema."""
        logger.info("Starting database schema creation...")
        
        drop_tables_sql = """
        DROP TABLE IF EXISTS FollowUpAction;
        DROP TABLE IF EXISTS RoutingGap;
        DROP TABLE IF EXISTS AuditLog;
        DROP TABLE IF EXISTS Workflow;
        DROP TABLE IF EXISTS Department;
        DROP TABLE IF EXISTS Employee;
        """
        
        create_schema_sql = """
        -- Department table
        CREATE TABLE Department (
            DepartmentID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL UNIQUE
        );

        -- Workflow table
        CREATE TABLE Workflow (
            WorkflowID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            DepartmentID INTEGER NOT NULL,
            FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
        );

        -- AuditLog table
        CREATE TABLE AuditLog (
            AuditID INTEGER PRIMARY KEY AUTOINCREMENT,
            WorkflowID INTEGER NOT NULL,
            Quarter TEXT NOT NULL,
            Issue TEXT NOT NULL,
            RootCause TEXT NOT NULL,
            Recommendation TEXT NOT NULL,
            FOREIGN KEY (WorkflowID) REFERENCES Workflow(WorkflowID)
        );

        -- RoutingGap table
        CREATE TABLE RoutingGap (
            GapID INTEGER PRIMARY KEY AUTOINCREMENT,
            WorkflowID INTEGER NOT NULL,
            Description TEXT NOT NULL,
            AgeHours INTEGER NOT NULL,
            Severity TEXT NOT NULL CHECK (Severity IN ('Low', 'Medium', 'High', 'Critical')),
            Status TEXT NOT NULL CHECK (Status IN ('Open', 'In Progress', 'Resolved')),
            FOREIGN KEY (WorkflowID) REFERENCES Workflow(WorkflowID)
        );

        -- FollowUpAction table
        CREATE TABLE FollowUpAction (
            ActionID INTEGER PRIMARY KEY AUTOINCREMENT,
            GapID INTEGER NOT NULL,
            DepartmentID INTEGER NOT NULL,
            AssignedTo TEXT NOT NULL,
            ActionDescription TEXT NOT NULL,
            DueDate DATE NOT NULL,
            Status TEXT NOT NULL CHECK (Status IN ('Not Started', 'In Progress', 'Completed', 'Overdue')),
            FOREIGN KEY (GapID) REFERENCES RoutingGap(GapID),
            FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
        );
        """
        
        try:
            # Execute drop statements
            logger.debug("Dropping existing tables...")
            for statement in drop_tables_sql.strip().split(';'):
                if statement.strip():
                    logger.debug(f"Executing: {statement.strip()}")
                    self.db.run(statement.strip())
            
            # Execute create statements
            logger.debug("Creating new tables...")
            for statement in create_schema_sql.strip().split(';'):
                if statement.strip():
                    logger.debug(f"Executing: {statement.strip()}")
                    self.db.run(statement.strip())
                    
            logger.info("Database schema creation completed successfully")
            
        except Exception as e:
            logger.error(f"Error creating database schema: {e}", exc_info=True)
            raise
    
    def _insert_dummy_data(self):
        """Insert dummy data into all tables."""
        logger.info("Starting dummy data insertion...")
        
        insert_data_sql = """
        -- Insert Departments
        INSERT INTO Department (Name) VALUES 
            ('Finance Operations'),
            ('Procurement & Vendor Mgmt'),
            ('Claims Processing'),
            ('Customer Service'),
            ('IT Operations'),
            ('Human Resources'),
            ('Supply Chain'),
            ('Quality Assurance');

        -- Insert Workflows
        INSERT INTO Workflow (Name, DepartmentID) VALUES 
            ('Invoice Processing', 1),
            ('Payment Authorization', 1),
            ('Budget Reconciliation', 1),
            ('Vendor Onboarding', 2),
            ('Purchase Order Processing', 2),
            ('Contract Management', 2),
            ('Insurance Claims Review', 3),
            ('Claim Settlement', 3),
            ('Fraud Detection', 3),
            ('Customer Support Ticket', 4),
            ('Complaint Resolution', 4),
            ('Service Request Processing', 4),
            ('System Maintenance', 5),
            ('Security Audit', 5),
            ('User Access Management', 5),
            ('Employee Onboarding', 6),
            ('Payroll Processing', 6),
            ('Performance Review', 6),
            ('Inventory Management', 7),
            ('Logistics Coordination', 7),
            ('Quality Control Inspection', 8),
            ('Compliance Audit', 8);

        -- Insert AuditLog entries
        INSERT INTO AuditLog (WorkflowID, Quarter, Issue, RootCause, Recommendation) VALUES 
            (1, 'Q1 2024', 'SLA breach - Invoice processing delayed', 'Manual verification bottleneck', 'Implement automated validation rules'),
            (1, 'Q2 2024', 'High error rate in invoice data entry', 'Lack of input validation', 'Add real-time validation checks'),
            (2, 'Q1 2024', 'Payment authorization timeout', 'Insufficient approval workflows', 'Redesign approval hierarchy'),
            (4, 'Q1 2024', 'Vendor onboarding taking too long', 'Missing documentation requirements', 'Create vendor portal with clear requirements'),
            (5, 'Q2 2024', 'Purchase orders stuck in approval', 'Manager unavailability', 'Implement delegation rules'),
            (7, 'Q1 2024', 'Claims review backlog', 'Insufficient staffing during peak period', 'Implement flexible staffing model'),
            (10, 'Q2 2024', 'Customer tickets not routed properly', 'Outdated routing rules', 'Update routing logic and train staff'),
            (13, 'Q1 2024', 'System maintenance overruns', 'Inadequate testing procedures', 'Enhance pre-maintenance testing'),
            (16, 'Q2 2024', 'Employee onboarding delays', 'Cross-department coordination issues', 'Create centralized onboarding dashboard'),
            (19, 'Q1 2024', 'Inventory discrepancies', 'Manual tracking errors', 'Implement barcode scanning system');

        -- Insert RoutingGap entries
        INSERT INTO RoutingGap (WorkflowID, Description, AgeHours, Severity, Status) VALUES 
            (1, 'Invoice stuck in validation queue - OCR confidence too low', 72, 'High', 'Open'),
            (1, 'Duplicate invoice detection failed - manual review needed', 24, 'Medium', 'In Progress'),
            (2, 'Payment over $10K requires additional approval but approver unavailable', 96, 'Critical', 'Open'),
            (4, 'Vendor tax documentation incomplete - blocking onboarding', 48, 'Medium', 'Open'),
            (5, 'Purchase order exceeds budget threshold - waiting for finance review', 120, 'High', 'Open'),
            (7, 'Insurance claim requires specialist review - no specialists available', 168, 'Critical', 'Open'),
            (8, 'Settlement amount calculation error - system bug identified', 36, 'High', 'In Progress'),
            (10, 'Customer ticket misrouted to wrong department 3 times', 18, 'Medium', 'In Progress'),
            (13, 'System backup failed - storage capacity exceeded', 12, 'Critical', 'In Progress'),
            (13, 'Database connection timeout during maintenance window', 6, 'Low', 'Open'),
            (16, 'New employee laptop not provisioned - IT ticket stuck', 80, 'Medium', 'Open'),
            (19, 'Inventory count mismatch - warehouse vs system discrepancy', 144, 'High', 'Open'),
            (21, 'Quality inspection checklist not completed - missing signatures', 60, 'Medium', 'Open'),
            (3, 'Budget reconciliation report generation failing', 30, 'Medium', 'Open'),
            (11, 'Complaint escalation path broken - manager not notified', 54, 'High', 'Open');

        -- Insert FollowUpAction entries
        INSERT INTO FollowUpAction (GapID, DepartmentID, AssignedTo, ActionDescription, DueDate, Status) VALUES 
            (1, 1, 'Sarah Johnson', 'Review OCR settings and adjust confidence thresholds', '2024-09-15', 'In Progress'),
            (1, 5, 'Mike Chen', 'Investigate OCR software configuration', '2024-09-12', 'Not Started'),
            (2, 1, 'David Smith', 'Manually verify invoice and update duplicate detection rules', '2024-09-08', 'In Progress'),
            (3, 1, 'Jennifer Wilson', 'Contact backup approver and establish delegation protocol', '2024-09-10', 'Not Started'),
            (4, 2, 'Robert Brown', 'Follow up with vendor for missing tax documents', '2024-09-14', 'In Progress'),
            (5, 1, 'Lisa Garcia', 'Review budget allocation and approve/reject purchase order', '2024-09-11', 'Not Started'),
            (6, 3, 'Mark Thompson', 'Identify available specialist or external consultant', '2024-09-13', 'Overdue'),
            (7, 5, 'Angela Rodriguez', 'Deploy hotfix for settlement calculation bug', '2024-09-09', 'In Progress'),
            (8, 4, 'Kevin Martinez', 'Update routing rules and retrain customer service team', '2024-09-16', 'Not Started'),
            (9, 5, 'Chris Lee', 'Provision additional storage and restart backup process', '2024-09-07', 'Completed'),
            (10, 5, 'Amanda Taylor', 'Investigate database connection pool settings', '2024-09-08', 'In Progress'),
            (11, 6, 'Ryan Anderson', 'Expedite laptop procurement and setup', '2024-09-12', 'In Progress'),
            (12, 7, 'Nicole White', 'Conduct physical inventory recount and system reconciliation', '2024-09-17', 'Not Started'),
            (13, 8, 'Daniel Harris', 'Contact quality team leads to complete missing signatures', '2024-09-11', 'In Progress'),
            (14, 1, 'Emma Davis', 'Restart report generation service and check system logs', '2024-09-09', 'In Progress'),
            (15, 4, 'James Clark', 'Fix escalation workflow and notify manager immediately', '2024-09-08', 'Not Started');
        """
        
        try:
            row_count = 0
            for statement in insert_data_sql.strip().split(';'):
                if statement.strip():
                    logger.debug(f"Executing insert: {statement.strip()[:50]}...")
                    self.db.run(statement.strip())
                    row_count += 1
            
            logger.info(f"Dummy data insertion completed. Executed {row_count} statements")
            
            # Verify data was inserted
            try:
                dept_count = self.db.run('SELECT COUNT(*) FROM Department')[0][0]
                workflow_count = self.db.run('SELECT COUNT(*) FROM Workflow')[0][0]
                audit_count = self.db.run('SELECT COUNT(*) FROM AuditLog')[0][0]
                gap_count = self.db.run('SELECT COUNT(*) FROM RoutingGap')[0][0]
                action_count = self.db.run('SELECT COUNT(*) FROM FollowUpAction')[0][0]
                
                logger.info(f"Data verification - Departments: {dept_count}, Workflows: {workflow_count}, AuditLogs: {audit_count}, RoutingGaps: {gap_count}, FollowUpActions: {action_count}")
                
            except Exception as verify_error:
                logger.warning(f"Could not verify data insertion: {verify_error}")
                
        except Exception as e:
            logger.error(f"Error inserting dummy data: {e}", exc_info=True)
            raise
