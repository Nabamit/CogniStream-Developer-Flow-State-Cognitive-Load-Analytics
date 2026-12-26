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


WP_013752591   1 MKHKy-----------------------lVLGLITTALLGCGEvqla------advAPVEldknteIADGTMMlkgqwit 51 
NP_463175      1 MRYDisrdaicygff---mrllkrvivvvLLGVILFMVRDdiryvyqlilkygdkpSALA------LSSYKAVi------ 65 
NP_312618      1 MKRKpl---------------------iaFFIAIFIALTIlilfp-------fnctYKKS------PQEHSLSf------ 40 
WP_011394853   1 MRRSpvirlsafsghlthcikhslrlaasITFSVGLVAHAEAI-----------------------EISLQLTe------ 51 
WP_011163327   1 MKTQi-----------------------vLTTLLSLSTSA--------------------------FAAEAVSvqka--- 28 
WP_084227438   1 MSGIgrltklkdkrmalfsdktrsrllliVLLLSTILSGClwfntvs---sattktTEVWd-----LNHYLLSktlt--- 69 
WP_002440959   1 MVNIcafgkvyr---------ksinialsFLALFFILGGGavyys-------lageVTVS------DPAYTLKmlkk--- 55 
WP_048481328   1 MSGKkrlw-----------------lllpLLLLSGWIAWHfpdysp----lksgieTEWD------LSRYQPIe------ 47 
WP_095977842   1 MSVPstv-----------------------------------------------ppAPLEvr---dARPERVDlpf--gp 28 
WP_114984092   1 MRTfln---------------------fvLLLLLSGMAHLPASa---------------------dPPQYNSIrllsv-- 36 
WP_013752591  52 EPNgdv------miDPQTSGLTV--WNDKLVSLSDRSadvsqrMQLHVISPdT-AKLSGkqmMLSLseslkdscfAGYiq 122
NP_463175     66 QQKpva------gvKSNLSGLTYsaEDRMLFAVINNP------PELVWLTT-E-GQLVG---RMPL---------QGI-- 117
NP_312618     41 -IKqlp-------ntVNLSSLTYnkEDDFLYATQNSP------AQLLKITK-S-GDIMD---RAPL---------PFI-- 90 
WP_011394853  52 SPSiknk----aqgLTEPSGLSMg-aNGDLWTVSDDT------AKLFRLNA-G-GAIID---SLDV---------TG--- 103
WP_011163327  29 ----------lpevGSNLSGITYnyDSDSYFLIQNNS------GNIFEYKV-DfTKPVR---TIRM---------TNLt- 78 
WP_084227438  70 ----------idgiEDNLSGITYhpDSGHLYGIVNNP------EQIVVISK-N-GQLLR---KIDL---------IGF-- 117
WP_002440959  56 -----------lpdvSNLSSLTYipEENILVATLNKP------ATLLKLTT-D-GDIIS---RSPL---------TFI-- 102
WP_048481328  48 PARhvd------giQENLSGITYhpPSGLLYAVTNRP------CKVHVLNK-N-GELQR---TIDL---------PGF-- 99 
WP_095977842  29 EQRvsqllpalskvVKEPSGIVFhpGRGTLFVVGDK-------GDVAELTR-E-GEVRQ---RARH---------DGL-- 85 
WP_114984092  37 ----------qslpVIDPSGLDLhsDPNYLWTVSDEPm-----GQIHRITT-G-GQIVE---SLPY---------LG--- 84 
WP_013752591 123 gnPDLEALVAVPDEpgVFLtITEDASsykglsescvtqygesgsvdypfvLIRLEVQqdnsv-----lmthARPLK--FS 195
NP_463175    118 --HDPESIAWSGGN--QFQ-IGSEKDg----------------------aVYKTQVDiqrg------tmqiISMVK--LE 162
NP_312618     91 --SDAETIEHIQGN--IFA-AVDEKTs----------------------eLFFFTVtkdm-------hisfRNKIQ--LE 134
WP_011394853 104 --AGFEGVAYDAKNs-RLI-AVKEESn----------------------eLFIINPGnkqli-----errkLSAVEg-FS 151
WP_011163327  79 -dADTEDIVYLGNN--QYA-ISTESNq----------------------vLI-LKIDevqttvdvrdsrddVQMMQ--LP 129
WP_084227438 118 --SDTESIDYVGGD--RFI-VSEERQq----------------------tISFVDIHdttte----vhysdVKTLA--LL 164
WP_002440959 103 --KDAETVEYIGDG--KLA-MVDERSs----------------------vLHIVNLAnlqp-------vkpVGTID--LQ 146
WP_048481328 100 --RDTESITYLYDN--FFV-IAEENLy----------------------nLMRVEITeates----ithdqAVRFN--LA 146
WP_095977842  86 ---GFEGITVGPDG--RLF-AIEERKkp---------------------rIHELDPQtlk--------lkaEYEVDttLK 130
WP_114984092  85 --EDMEGITYDPETd-TLW-IVEERAr----------------------lMKQLDRDgni---------lqTRSLN--IG 127
WP_013752591 196 PSfnlg--dypNDGIEGLALSQDG-RLYFALERDAQdraRIFTTTLNQDTwlhe----------------gfiVVEDskv 256
NP_463175    163 GYdk-----akNKGLEGTAWDAKNeRLYAAKERKPI---MIKEVEMSKNGitralp------------saitaSVSD--- 219
NP_312618    135 KFnk------kNRGFEGLAWKADDrMLFVAKERRPS---KIFIYQLSPDLlsvkqati--------pealndiRVND--- 194
WP_011394853 152 QAapyfsqggaNKGLEGIAWNPVDgSFYVIKEGEPG---VLIHLSSDLNRviktv-------------klsetGVSDddt 215
WP_011163327 130 APak------hNKGLEGVCFSKKHnTFYAVQEKKPK---RIFEWARPSHGndiadaaalgvkepfdtekilkhVMSD--- 197
WP_084227438 165 PPek------aNKGIEGIAFSSQHgVFFVQ--EKPA---RIMHFALENDTqtnqfdv----------mknlrlEVGD--- 220
WP_002440959 147 FItp-----ksNRGFEGMAWDADKkTLYVAKERDPY---GLYSVKWDASNhitgiykv--------nellknvNVKD--- 207
WP_048481328 147 EEdd------dNNGIEGVAWSQQFg-LFAVNETPPT---LLHQPVDEWGMgvdlsg-----------llsmrlKVRD--- 202
WP_095977842 131 GArvvg--esrNKSAEGLCYVPEQdAFYVVNQSPPWl--VKLRVPLDKKEgkakale----------avdlssAVRQq-- 194
WP_114984092 128 QPn-------eNDGPEGITLNQLNrHFFVANEKNPR---IIWELNSNLDiirtthi-----------nfespfDITD--- 183
WP_013752591 257 klpafkhgnhpINALEL-YERDGHEYLFAAa--rNDEKLWLVD-LAGQQETLIiNLGFYaavnepddicpawepmDNASI 332
NP_463175    220 -----------VSGLEY-HAPTDSLLVLSD----ESKMILEVS-SEWRVRDRL-FLTAEwsg----------lrdDIPQP 271
NP_312618    195 -----------ISGLAF-N--NESLMILSD----ESRKLLKFNlTEMSFIEML-DLTKGnhs----------ltsDLPQP 245
WP_011394853 216 al-----ddidYSGLTV-IPEHNLLAIVSD----KAARVFFYDlQSGQVKGSA-ELMRPakap--------gkfkAVRKA 276
WP_011163327 198 -----------LSACIY-DDKNNQLLLLSH----ESSRVMRLT-RQGQVVSTT-DLPLLp-----------------DQY 242
WP_084227438 221 -----------FSGLTLlQGLDERLLVLSD----DSNSLHVID-LAGQEKSRI-RLGTGpyr----------lwpKMAQP 273
WP_002440959 208 -----------ISALNF-D--KGNLFILSD----QSKGLVQID-PEGKVTGVL-NLRAGhhg----------lekDVPQA 257
WP_048481328 203 -----------YAGLSVlPGKEDKLLILSE----SSDSLHVVD-MQGRELSRL-SLRAGklg----------ligWLWQP 255
WP_095977842 195 -----------ASDVHY-DAATGHFLITESgaglEKGAVHEVT-REGKRVHHF-AVPGV-------------------RA 241
WP_114984092 184 -----------ISGLFH-EAVRGELWILSD----ESRKIVVAG-TDLIPRYHF-DL-------------------NIVKP 226
WP_013752591 333 EGLTI--IDDT-LWMVNDPwkkvylnnisceqnraKfekmaPLLFNLPIqdawftlggDE 389
NP_463175    272 EGIAMd-NENN-LYIVSEP----------------------NLFYKFSCdiqnd------ 301
NP_312618    246 EGIVTl-PDES-IYVASEP----------------------DILAKFVP---------NK 272
WP_011394853 277 EGVAYdsKSGT-LYVVSDKd---------------------AALYAYKLimqe------- 307
WP_011163327 243 EGMTFt-KDGK-LIVVSEP----------------------NIVVILK------------ 266
WP_084227438 274 EGVTTd-AEGN-IYIVGEP----------------------NQFMVLTR---------TR 300
WP_002440959 258 EGVASd-SAGN-IYVASEP----------------------NLFYKFVP---------LA 284
WP_048481328 256 EGVAVd-NDGR-IYVVGEP----------------------NQFLVLERrpdr------- 284
WP_095977842 242 EGLALd-DAGR-AYIADDA----------------------GGVLRIKR----------- 266
WP_114984092 227 EGIAVd-FEGRrLYVVCDA----------------Q-----NRLYTYRL---------ET 255
