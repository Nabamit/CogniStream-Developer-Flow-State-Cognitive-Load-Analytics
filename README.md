# CogniStream-Developer-Flow-State-Cognitive-Load-Analytics


CogniStream: Developer Flow-State & Cognitive Load Analytics
📌 Project Overview
CogniStream is a developer analytics project designed to analyze developer productivity beyond traditional metrics such as lines of code, commits, or tickets completed.

The project focuses on understanding:

Developer flow state
Cognitive load
Context switching
Developer activity
Interruptions
Productivity patterns
The goal is to identify factors that may interrupt focused development work and provide meaningful insights through analytics and visualization.

🎯 Problem Statement
Traditional engineering productivity metrics such as commits, tickets closed, or lines of code measure output but do not explain the friction involved in the development process.

CogniStream aims to analyze developer activity and identify patterns related to focused work, interruptions, and context switching.

For example, instead of only showing how many commits a developer made, the project aims to identify how much uninterrupted development time they had and what activities interrupted their workflow.

💡 Key Use Case
An Engineering Manager can use the CogniStream dashboard to understand:

How much time developers spend coding
How frequently developers are interrupted
Which sources cause interruptions
How long uninterrupted flow sessions last
How much context switching occurs
How cognitive load relates to productivity
This can help organizations improve developer experience and reduce unnecessary interruptions.

🛠️ Planned Technology Stack
Technology	Purpose
Excel	Initial data cleaning and validation
Python & Polars	Data processing
Apache Airflow	Data orchestration
ClickHouse	Event-log storage and analytics
FastAPI	Backend API
React	Frontend
Tremor.js	Dashboard components
Power BI	Exploratory analytics and visualization
GitHub	Version control and documentation
📊 Data Sources
The initial datasets used for the project include:

GitHub Developer Productivity Dataset
AI Developer Productivity Dataset
Jira Dataset
These datasets provide information related to developer activity, productivity, cognitive load, distractions, commits, issues and task activity.

🧹 Current Progress — Data Cleaning
The project is currently in the data cleaning and preparation stage.

GitHub Dataset
Initial cleaning includes:

Checking duplicate records
Checking missing values
Validating numerical fields
Checking developer identifiers
Reviewing productivity-related fields
Standardizing column names
AI Developer Productivity Dataset
Initial cleaning includes:

Checking duplicate records
Checking missing values
Validating numerical fields
Checking coding hours
Checking distraction values
Checking cognitive-load values
Checking productivity-related metrics
Jira Dataset
The original Jira dataset contains a large number of columns.

Only relevant fields are being retained for CogniStream analysis, including:

Issue key
Issue type
Status
Priority
Assignee
Created
Updated
Resolved
Time spent
Project name
The dataset is also being checked for duplicates, missing values, unnecessary spaces, date formatting and numerical consistency.

🧠 Planned Analytics
The final project will focus on metrics such as:

Total coding hours
Developer activity
Flow-state duration
Number of flow sessions
Average flow duration
Context switches
Interruption frequency
Interruption sources
Cognitive load
Productivity score
Context-switching tax
📅 Development Plan
Week 1
Collect datasets
Understand data sources
Begin data cleaning
Validate data quality
Week 2
Complete data preparation
Build data model
Prepare event-based activity data
Begin analytical calculations
Week 3
Develop flow-state logic
Analyze interruptions
Calculate context-switching metrics
Build dashboard visualizations
Week 4
Develop API layer
Integrate analytics
Refine dashboard
Test and document the final project
🚧 Current Status
Status: Data Cleaning & Preparation

Completed:

Project repository created
Initial datasets collected
Dataset structure reviewed
Relevant Jira columns identified
Initial Excel cleaning started
Next:

Complete cleaning of all datasets
Create a unified developer/activity data model
Develop analytical metrics
Build Power BI dashboard
Implement additional project architecture
👥 Project
CogniStream is being developed as part of an internship project at Infotact Solutions.

📌 Note
The datasets currently being used include public/synthetic productivity data. The final project will focus on demonstrating the analytical methodology rather than monitoring real individual developers.
