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


From Wikipedia, the free encyclopedia
Microsoft Power BI


Developer	Microsoft
Release	July 11, 2011; 15 years ago
Stable release(s) [±]
Windows	December 2026 Update (2.161.732) / December 14, 2026; 4 days ago[1][2][3]
Android	2.2.260616 (Build 21311025) / June 17, 2026; 6 months ago[4][5]
iOS[a]	38.9 / December 10, 2026; 8 days ago[6]
M365 ecosystem	1.20 / May 7, 2026; 7 months ago[7]
Operating system	
Windows 10, 11
Android 8+
iOS 18+[b]
watchOS 4+
web 
Discontinued
Type	Data visualization
Business intelligence
License	Proprietary
Website	powerbi.microsoft.com 
Microsoft Power BI is an interactive data visualization, database management, and data modeling software product developed by Microsoft with a primary focus on business intelligence (BI).[8] It is part of the Microsoft Power Platform.

Power BI is a collection of software services, apps, and connectors that work together to turn various sources of data into static and interactive data visualizations. Data may be input by reading directly from a database, webpage, PDF, or structured files such as spreadsheets, CSV, XML, JSON,[9] XLSX, and SharePoint.[10]

General
Power BI provides cloud-based BI (business intelligence) services, known as "Power BI Services", along with a desktop-based interface, called "Power BI Desktop". It provides data warehouse capabilities including data preparation, data mining, and interactive dashboards.[11]

In March 2016, Microsoft released an additional service called Power BI Embedded on its Azure cloud platform.[12] One main differentiator of the product is the ability to load custom visualizations.

History
The software originated from the Microsoft Excel add-ins Power Query, Power Pivot, and Power View. It was conceived by Thierry D'Hers and Amir Netz of Microsoft's SQL Server Reporting Services team,[13] and designed by Ron George in the summer of 2010 under the name Project Crescent.[14] Project Crescent became available for public download on 11 July 2011, bundled with SQL Server Codename Denali.[15] Renamed Power BI, the application was unveiled in September 2013 as Power BI for Office 365.[16] Over time, Microsoft added features like questions and answers, enterprise-level data connectivity, and security options via Power BI Gateways.[11] Power BI was released to the general public on 24 July 2015, and is available for desktop, web, and mobile platforms.[17]

On 14 April 2015, Microsoft announced that it had acquired the Canadian company Datazen, to "complement Power BI, our cloud-based business analytics service, rounding out our mobile capabilities for customers who need a mobile BI solution implemented on-premises and optimized for SQL Server." [18] Most of the 'visuals' in Power BI started life as Datazen visuals.

Key components

Example of a screenshot from the software
Key components of the Power BI ecosystem are as follows:

Power BI Desktop[19]
The Windows desktop-based application for PCs, primarily for designing and publishing reports to the service.
Power BI Service
The SaaS-based (software as a service) online service. This was formerly known as Power BI for Office 365, now referred to as PowerBI.com or simply Power BI.
Power BI Mobile Apps
Power BI Mobile apps are for Android and iOS devices, as well as for Windows phones and tablets.
Power BI Gateway
Gateways are used to sync external data in and out of Power BI and are required for automated refreshes. In enterprise mode, it can also be used by Microsoft Power Automate (previously called Flows) and PowerApps in Office 365.
Power BI Embedded
Power BI REST API can be used to build dashboards and reports into the custom applications that serve Power BI users and non-Power BI users.
Power BI Report Server
An on-premises Power BI is a reporting product for companies that choose not to store data in the cloud-based Power BI Service.
Power BI Premium
Capacity-based offering that includes flexibility to publish reports broadly across an enterprise without requiring recipients to be licensed individually per user. This provides greater scale and performance than shared capacity in the Power BI Service.
Power BI Visuals Marketplace
A marketplace of custom visuals and R-powered visuals.[20]
Power BI Dataflow[21]
A Power Query implementation in the cloud that can be used for data transformations to make a common Power BI Semantic Model, which can then be made available for report developers through Microsoft's Common Data Service. For example, it can be used as an alternative to doing transformations in SSAS and may ensure that several report developers use data that has been transformed similarly.
Power BI Semantic Model[22]
A Power BI Semantic Model (formerly Dataset) can work as a collection of data for use in Power BI reports, and can either be connected to or imported into a Power BI Report.[23] A semantic model can be connected to and get its source data through one or more dataflows. In October 2026, announced it's support for Apache OSSIE by releasing Apache Ossie Microsoft Converter [24]
Power BI Datamart
Within Power BI, the datamart is a container that combines Power BI Dataflows, datasets, and a type of data mart or data warehouse (in the form of an Azure SQL Database) into the same interface. The interface then has the possibility of being a single place for the administration of both the ETL layer (Dataflow), an intermediary data mart (with for instance storage of star schemas, dimension tables, fact tables), and finally the modeling layer (dataset).
Power BI Datahub
A data hub for discovering Power BI datasets within an organization's Power BI Service so that datasets may be reused from one central location. It offers details on the things as well as an access point for working with them, such as building reports on top of them, utilizing them with Excel's Analyze feature, accessing settings, controlling permissions, and more.[25]
Power Query
Further information: Power Query
ETL processes in both the web and desktop versions of Power BI are facilitated in Power Query through built-in connectors to pull data from a wide variety of sources. Power Query provides a GUI which allows users to perform many common data preparation operations without needing to write code, though more advanced operations may be performed through expressions written in the M formula language.[26]
