# python_scripts

A Collection of Python Scripts - some organized into sub repositories.

## Sub Repositories

### Outlook Email Template (python_outlook_template)
[![python-version](https://img.shields.io/badge/python-3.14.3-blue)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![f5py](https://img.shields.io/badge/appscript-darkblue)](https://appscript.sourceforge.io/py-appscript/index.html)

An email draft will open in outlook, ready for final touches and/or to be sent.

### F5 Extract and Parse Workflow 1 (workflow_1_extract_and_parse)
[![python-version](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![f5py](https://img.shields.io/badge/f5py-0.3.0-red)](https://pypi.org/project/f5py)

Extracts F5 configuration from F5 Qkview file.

Convert to JSON for easier parsing.

Parse config and output no SNAT Virtual Servers

Continue to parse previous output and output no SNAT details summary

### F5 Extract and Parse Workflow 2 (workflow_2_extract_merge_combine)
[![python-version](https://img.shields.io/badge/python-3.14.3-blue)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Extracts F5 configuration and Certificates from F5 Qkview, UCS, or generic tar.gz file.

Modifies BigDB.dat files to support VE licensing.

Organize and assist with merging.

TODO: Directly assist with merging.

Assist with Re-Archiving.

## F5 UCS workflows

Similar to other F5 workflows, but focused on ucs based device migrations.

## F5 - Netscaler to F5 Migration workflows

Similar to other F5 workflows, but focused on using F5 Flipper or similar tool to convert from NS to BIG-IP using AS3 based configurations.

## Others
[![python-version](https://img.shields.io/badge/python-3.14.3-blue)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![f5py](https://img.shields.io/badge/f5py-0.3.0-red)](https://pypi.org/project/f5py)

F5 AS3 Parsing

F5 Convert to JSON for easier parsing

F5 Extract configs from Qkview file all configuration

F5 Extract no snat configs and produce summary

F5 Parse bigip.conf (normal and oneline) to dictionary format

Apstra Update cable map JSON from updated cable map CSV file

## Authors
Michael Johnson ([@samualblair](https://github.com/samualblair))

## Versioning
[![CalVer](https://img.shields.io/static/v1?label=CalVer&message=YY.0M.0D)](https://calver.org/)

* 2026.12.11 - Updated ucs workflow 2 with a rearchive script
* 2026.12.09 - Updated f5py scripts with inline script requirements including python 3.12
* 2026.12.02 - Updated f5_ihealth_report_workflows - added API error handling for Login and Pulling Reports
* 2026.11.23 - Updated f5_ihealth_report_workflows - added report processing for pulling unused objects if found into clean lists and json report
* 2026.10.21 - Updated f5_ihealth_report_workflows - proper TLS certificate validation now performed
* 2026.09.23 - Optimized tar usage - Workflow 2 and F5 UCS workflow 3 when extracting certs and configs
* 2026.05.13 - Updated iHealth QKview reporting workflow
* 2026.03.17 - Updated NS to BIG-IP workflow and AS3 parsing - added F5 Flipper JSON to AS3 and NS Lines mass export parsing script
* 2026.03.05 - Updated NS to BIG-IP workflow and AS3 parsing - scripts for clean up of nodes and tcp profiles
* 2026.02.24 - Added Apstra Cable Map update helper - create json updated file using an updated csv file
* 2026.02.09 - BugFix in as3 parsing function - app and tenant name adjustments now accounts for already updated names - also refactored to look for _app instead of -app
* 2025.12.20 - Added NS to BIG-IP workflows
* 2025.04.27 - BugFix - Added additional escaping fixes - refactored cleanup script around find for workflow 2 and ucs workflows
* 2025.05.17 - Small output cleanup in ucs migration workflow, usage file updates
* 2025.05.15 - Improved ucs migration workflows with file transfer and cleanup options
* 2025.05.08 - Added ucs migration workflows and basic macos dot file removal
* 2025.04.21 - BugFix - Enclosed filepath/name in quotes to allow for space and other special characters for workflow 1, workflow 2, and extract
* 2025.04.17 - Added Script for extract, modify BigDB.dat, and re-archive script for workflow 2
* 2025.04.15 - Added BigIP tmsh to Dictionary parsing script
* 2025.04.08 - Added BigDB.dat modify for VE change script to workflow 2
* 2025.04.07 - Folder recursion Fixes
* 2025.04.03 - Addition of workflow 2
* 2025.04.02 - Compare and Except refactoring, added UCS support for extracting bigip configs
* 2025.02.05 - Addition of outlook template
* 2025.01.21 - General release
* Pre-release development
