# CogniStream – Developer Flow-State & Cognitive Load Analytics

<p align="center">

**Understand Developer Productivity Beyond Code and Commit Counts.**

An intelligent developer analytics platform designed to identify workflow interruptions, analyze context switching, and uncover patterns that affect focused engineering work.

![Status](https://img.shields.io/badge/Project-Under%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![Apache Airflow](https://img.shields.io/badge/Orchestration-Apache%20Airflow-017CEE)
![ClickHouse](https://img.shields.io/badge/Database-ClickHouse-yellow)
![Polars](https://img.shields.io/badge/Data%20Processing-Polars-CD792C)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)

</p>

---

## 1. Overview

Traditional software engineering productivity metrics often focus on lines of code, commits, and completed tickets. However, these metrics do not explain how efficiently developers work or what interrupts their concentration.

**CogniStream** aims to solve this problem by analyzing developer activity across multiple engineering tools and transforming timestamped activity events into meaningful workflow insights.

The platform focuses on understanding:

- Developer focus and uninterrupted work periods.
- Context switching between development tools.
- Workflow interruptions and their potential triggers.
- Patterns that may affect developer concentration.
- The impact of poorly timed notifications and engineering activities.

The goal is to help engineering teams understand workflow friction and create an environment that supports deeper, more focused work.

## 2. Problem Statement

Engineering teams frequently measure productivity through output-based metrics such as:

- Lines of code written.
- Number of commits.
- Tickets completed.
- Pull requests merged.

These metrics measure activity and output, but they fail to capture the friction developers experience during their work.

For example, frequent Slack notifications, unexpected task changes, and continuous tool switching can interrupt focused development sessions.

CogniStream addresses this gap by analyzing the development process rather than simply counting its outputs.

## 3. Proposed Solution

CogniStream collects developer activity events from multiple sources, processes them into a unified analytical dataset, and identifies patterns related to focus and context switching.

The system will:

1. Collect activity events from GitHub, Jira, Slack, and IDE activity sources.
2. Schedule and orchestrate data extraction pipelines.
3. Store timestamped events in ClickHouse.
4. Clean and transform event data using Python and Polars.
5. Analyze interruptions, context switches, and continuous work sessions.
6. Expose aggregated analytics through FastAPI.
7. Present insights through an interactive React dashboard.

## 4. Key Features

| Feature | Description |
|---|---|
| Activity Monitoring | Consolidates developer activity from multiple tools. |
| Flow-State Analysis | Identifies potential uninterrupted focus periods. |
| Context-Switching Analysis | Measures transitions between tools and activities. |
| Interruption Detection | Identifies events that may disrupt development workflows. |
| Workflow Analytics | Reveals patterns in developer activity over time. |
| Interactive Dashboard | Presents analytical insights through visualizations. |

*These are the planned capabilities of the project.*

## 5. System Architecture

```mermaid
flowchart TD
    A[GitHub Activity]
    B[Jira Activity]
    C[Slack Events]
    D[IDE ActivityWatch]

    A --> E[Python Data Extraction]
    B --> E
    C --> E
    D --> E

    E --> F[Apache Airflow]
    F --> G[ClickHouse]
    G --> H[Python + Polars]
    H --> I[Flow-State Analytics]
    I --> J[FastAPI]
    J --> K[React + Tremor Dashboard]
```

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction, processing, and analytics |
| Apache Airflow | Workflow orchestration and scheduling |
| ClickHouse | High-performance analytical database |
| Polars | Data cleaning and transformation |
| FastAPI | Backend API development |
| React | Frontend application |
| Tremor.js | Dashboard components and visualizations |
| Git & GitHub | Version control and collaboration |

## 7. Project Methodology

CogniStream follows a modular data engineering and analytics workflow.

**Phase 1 – Data Ingestion**

- Develop Python extraction scripts.
- Connect mock GitHub, Jira, Slack, and IDE activity sources.
- Collect timestamped developer activity events.

**Phase 2 – Workflow Orchestration**

- Configure Apache Airflow.
- Develop scheduled DAGs.
- Automate data extraction and pipeline execution.

**Phase 3 – Data Storage and Processing**

- Deploy ClickHouse.
- Design an optimized event storage schema.
- Clean and transform event data using Polars.
- Load processed data into analytical tables.

**Phase 4 – Flow-State Analytics**

- Identify continuous work sessions.
- Detect interruption events.
- Calculate context-switching patterns.
- Analyze workflow friction.

**Phase 5 – Backend Development**

- Build FastAPI endpoints.
- Retrieve aggregated analytics from ClickHouse.
- Provide structured responses for the dashboard.

**Phase 6 – Dashboard and Integration**

- Develop interactive React dashboards.
- Integrate Tremor.js visualizations.
- Display focus periods, interruptions, and context-switching insights.
- Perform end-to-end testing.

## 8. Planned Analytics Metrics

| Metric | Purpose |
|---|---|
| Focus Duration | Measures continuous periods of development activity. |
| Interruption Frequency | Counts detected interruptions during work sessions. |
| Context Switch Count | Measures transitions between tools or activities. |
| Average Flow Block | Calculates the average duration of uninterrupted work blocks. |
| Context-Switching Tax | Estimates time associated with workflow transitions and interruptions. |

**Important:** Flow state and cognitive load are inferred from activity patterns. They are not direct measurements of a developer's mental state.

## 9. Project Structure

The following is the proposed repository structure. Directories will be added as development progresses.

```text
CogniStream-FlowState-Analytics/
│
├── airflow/
│   └── dags/
│
├── ingestion/
│   ├── github/
│   ├── jira/
│   ├── slack/
│   └── ide/
│
├── processing/
│   ├── cleaning/
│   └── transformations/
│
├── analytics/
│   ├── flow_state/
│   ├── interruptions/
│   └── context_switching/
│
├── database/
│   └── schemas/
│
├── backend/
│   └── api/
│
├── frontend/
│
├── tests/
│
├── docs/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 10. Privacy and Responsible Analytics

CogniStream is intended to support workflow improvement, not employee surveillance.

The project will follow these principles:

- Begin development with synthetic or mock activity data.
- Avoid collecting unnecessary personal information.
- Do not analyze private Slack message content.
- Focus on aggregated workflow patterns.
- Treat inferred focus indicators as estimates, not psychological diagnoses.
- Use analytics to identify process improvements rather than rank individual developers.

## 11. Expected Outcomes

The intended outcome is an analytics platform that helps engineering teams:

- Understand how development workflows are structured.
- Identify frequent interruptions.
- Discover context-switching patterns.
- Understand potential barriers to uninterrupted work.
- Make more informed decisions about notification timing and workflow design.

## 12. Current Development Status

**Project Status: Under Development**

| Component | Status |
|---|---|
| Repository Setup | Completed |
| Project Architecture | Planned |
| Data Ingestion | Pending |
| Airflow Pipelines | Pending |
| ClickHouse Integration | Pending |
| Polars Processing | Pending |
| Flow-State Analytics | Pending |
| FastAPI Backend | Pending |
| React Dashboard | Pending |
| End-to-End Integration | Pending |

## 13. Future Scope

Potential future enhancements include:

- Advanced workflow pattern detection.
- More sophisticated interruption analysis.
- Historical developer activity trends.
- Configurable notification and interruption analytics.
- Team-level workflow insights.
- Predictive analysis of workflow friction.

## 14. Team and Development

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics

**Development Approach:** Collaborative development with separate individual contributions and shared integration.

**Version Control:** Git and GitHub

**Repository:** [CogniStream-FlowState-Analytics](https://github.com/Deepa2501/CogniStream-FlowState-Analytics)

---

<p align="center">

**CogniStream**

*Measure the Flow. Understand the Friction. Improve the Workflow.*

</p>


Copilot Search Branding

Like

Dislike
Power Pivot is Excel’s data-modeling engine for connecting multiple tables, handling large datasets, and creating advanced calculations with DAX. It works with the Excel Data Model and complements Power Query, which is mainly used to import and clean data.
What Power Pivot does
Connects tables using relationships, similar to a relational database.
Creates Data Models containing multiple related tables.
Calculates metrics with DAX, such as totals, ratios, year-over-year growth, and rolling averages.
Supports PivotTables and PivotCharts based on the model.
Handles larger datasets more efficiently than relying on worksheet formulas and repeated lookups.
Works with Power Query: Power Query prepares the data; Power Pivot models and analyzes it. 
Microsoft
Microsoft
+1
How to enable it in Excel
Open Excel.
Select File → Options.
Choose Add-ins.
At the bottom, set Manage to COM Add-ins.
Select Go.
Check Microsoft Power Pivot for Excel.
Select OK.
The Power Pivot tab should then appear on the ribbon. Availability can vary by Excel edition, but Microsoft lists support for Excel for Microsoft 365, Excel 2024, Excel 2021, Excel 2019, and Excel 2016. 
Microsoft
Microsoft

Basic workflow
Import and clean data with Power Query.
Load the tables into the Data Model.
Open Power Pivot → Manage.
Create relationships between tables using matching key columns.
Create measures with DAX.
Insert a PivotTable using This Workbook’s Data Model.
Add slicers, filters, charts, or KPIs.
Example DAX measures
DAX

Copy
Total Sales :=
SUM(Sales[Amount])
DAX

Copy
Total Profit :=
SUM(Sales[Revenue]) - SUM(Sales[Cost])
DAX

Copy
Profit Margin :=
DIVIDE([Total Profit], [Total Sales])
Measures are generally preferable to calculated columns for aggregated reporting because they calculate in the context of the PivotTable or report filters. Microsoft provides separate guidance for calculated columns, calculated fields—also called measures—and DAX context. 
Microsoft
Microsoft

Power Pivot vs. Power Query vs. PivotTable
Tool	Main purpose
Power Query	Import, clean, transform, and combine data
Power Pivot	Build relationships, create a Data Model, and write DAX
PivotTable	Summarize and interact with the modeled data
Power BI	Build broader interactive reports and publish them for sharing
A typical Excel analytics workflow is therefore: Power Query → Power Pivot/Data Model → PivotTable or PivotChart. 
Microsoft
Microsoft
+1

When to use Power Pivot
Use it when you need to:

Analyze several related tables without merging them into one sheet.
Replace complex chains of VLOOKUP, XLOOKUP, or helper columns.
Create reusable business metrics.
Analyze sales, inventory, finance, customer, or operational data.
Build reports that refresh when source data changes.
Work with datasets too large or complex for ordinary worksheet formulas.
Power Pivot is most useful when the problem is data modeling and reusable analysis, not merely creating a simple one-table PivotTable.
