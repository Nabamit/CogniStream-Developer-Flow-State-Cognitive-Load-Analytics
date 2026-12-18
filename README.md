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




Layouts
EJS does not have a dedicated layout or block-inheritance system. Instead, you compose pages from partials using includes, which is flexible enough to cover the common header/content/footer pattern.

Header and footer
Wrap each page’s content between a shared header and footer:

<%# page.ejs %>
<%- include('header'); -%>

<h1><%= title %></h1>
<p>This is the page body.</p>

<%- include('footer'); -%>

<%# header.ejs %>
<!DOCTYPE html>
<html>
  <head>
    <title><%= title %></title>
  </head>
  <body>

<%# footer.ejs %>
  </body>
</html>

Because the header and footer share the same data scope as the page, title is available in all three templates.

Passing data into partials
Partials can take their own arguments. Pass them as the second argument to include():

<%- include('nav', { current: 'home' }); -%>

A note on trimming
Use the newline-trimming close tag -%> after an include() (as above) to keep your generated HTML from accumulating blank lines. See Tags for the full set of whitespace controls.

Caching
EJS compiles each template into a JavaScript function. Caching stores that compiled function so repeat renders of the same template skip the compile step.

Enabling the cache
Set the cache option to true. Because cached functions are keyed by file path, you must also provide a filename:

import ejs from 'ejs';

const html = ejs.render(template, data, {
  cache: true,
  filename: '/path/to/template.ejs',
});

When you render through ejs.renderFile() or Express, filename is set for you: just pass cache: true.

Swapping in a custom cache
By default EJS caches into a plain object that grows without bound. For long-running servers, assign your own cache (anything with set, get, and reset methods) to ejs.cache. An LRU cache is a common choice:

import ejs from 'ejs';
import { LRUCache } from 'lru-cache';

ejs.cache = new LRUCache({ max: 100 }); // keep the 100 most-recent templates

Clearing the cache
Call ejs.clearCache() to empty the cache, useful in development when templates change on disk:

ejs.clearCache();

Custom File Loader
The default file loader is fs.readFileSync. To customize how template files are read off disk, assign your own function to ejs.fileLoader:

import ejs from 'ejs';
import fs from 'fs';

const myFileLoader = function (filePath) {
  return 'myFileLoader: ' + fs.readFileSync(filePath);
};

ejs.fileLoader = myFileLoader;

With this you can preprocess a template before it is read, for example to strip a custom header or pull templates from somewhere other than the filesystem.

Client-Side Support
EJS runs in the browser as well as on the server. Because browsers have no filesystem, a few file-oriented features behave differently. See the caveats below.

Add the script
Download ejs.js or ejs.min.js from the latest release and drop it in a script tag. EJS attaches itself to the global ejs object:

<script src="ejs.min.js"></script>
<script>
  const people = ['geddy', 'neil', 'alex'];
  const html = ejs.render('<%= people.join(", "); %>', { people });
  document.body.innerHTML = html;
</script>

Alternatively, compile it yourself: clone the repository and run jake build (or $(npm bin)/jake build if jake is not installed globally).

Caveats in the browser
renderFile is unavailable. There is no filesystem to read from, so use ejs.render() (or ejs.compile()) with a template string instead.
File-based includes don’t work by default. Relative include() paths resolve against the filesystem. In the browser, supply your partials through the includer option, preload them as strings, or pass an include callback as the third argument to a compiled function:
const str = "Hello <%= include('file', {person: 'John'}); %>";
const fn = ejs.compile(str);

fn(data, null, function (path, d) { // include callback
  // path -> 'file'
  // d -> {person: 'John'}
  // Return the contents of the file as a string
}); // returns the rendered string

Options
All EJS rendering functions (ejs.render(), ejs.renderFile(), and ejs.compile()) accept an optional options object as their final argument.

Common options
Option	Default	Description
cache	false	Compiled functions are cached; requires filename. See Caching.
filename	—	The template’s path. Used as the cache key and to resolve relative includes.
root	—	Project root for includes with an absolute path (e.g. /file.ejs). May be an array.
views	—	Array of paths searched when resolving relative includes.
context	null	Function execution context (this) inside the template.
compileDebug	true	When false, no debug instrumentation is compiled.
escape	HTML escape	The escaping function applied to <%= output.
Delimiter options
Option	Default	Description
delimiter	%	The inner delimiter character.
openDelimiter	<	The opening delimiter character.
closeDelimiter	>	The closing delimiter character.
See Custom Delimiters for examples.

Output & scope options
Option	Default	Description
strict	false	Generate the function in strict mode (disables with).
_with	true	Whether to use with(){} for the data scope. Disabling implies strict.
localsName	locals	Name of the object holding locals when with is disabled.
destructuredLocals	[]	Locals always destructured from the data object (available even in strict mode).
outputFunctionName	—	If set (e.g. 'echo'), exposes a print function for use inside scriptlet tags.
rmWhitespace	false	Remove all safe-to-remove whitespace: leading/trailing whitespace on each line, and blank lines. Because trailing spaces are removed first, -%> reliably trims the newline after a tag.
async	false	Use an async function for rendering, enabling await inside templates. Depends on async/await support in the JS runtime.
Advanced
Option	Default	Description
debug	false	Output the generated function body for inspection.
includer	—	Custom function to resolve and load includes.
unsafePrototypeLocals	false	Exposes the prototype chain of the locals object inside templates. Enabling it disables the v6 prototype-pollution mitigation.
Tip

When rendering through Express, filename and cache are managed for you. You typically only need to pass your own template data.

CLI Usage

