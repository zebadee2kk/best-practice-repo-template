# best-practice-repo-template

Ultimate GitHub Repository Template focusing on Security, Development Playbooks, and Scalable Project Management.

## Overview

A brief overview of the project.

## Features

- Feature 1
- Feature 2

## Installation

```bash
# installation steps
```

## Usage

```python
# example usage
```

## Document check

`scripts/docs_check.py` finds broken relative links and anchors, current documents without an owner, status or last-checked date, stale current documents, and two documents that claim one subject. It needs only Python 3.9 or later and git. It reads files and makes no network calls.

This repository holds the only copy. Do not copy the script into another repository; run it from a checkout of this one placed beside yours:

```bash
python ../best-practice-repo-template/scripts/docs_check.py
```

Each repository keeps its own settings in `.docs-check.json` and its existing findings in `.docs-check-baseline`. Only new findings fail. Make the first baseline with `--update-baseline`; after that, only remove lines. The settings are described at the top of the script. Use `--as-of YYYY-MM-DD` to repeat an earlier result. In a new repository made from this template, delete the copied `.docs-check-baseline` and fill in the owner, status and date placeholders.

## Contributing

Please read CONTRIBUTING.md for details.

## License

See LICENSE for licensing information.