# Uzbek Morphology Project

This project focuses on the morphological analysis of the Uzbek language. It aims to provide tools and resources for processing and analyzing Uzbek linguistic data, particularly in the context of Universal Dependencies (UD) frameworks.

## Project Structure

- **.github/**: Contains GitHub-related files, including instructions for using GitHub Copilot.
- **docs/**: Documentation files, including master prompts, journal checks, and literature references.
- **data/**: 
  - **raw/**: Contains raw datasets for UD_Uzbek-UzUDT and UD_Uzbek-UT.
  - **processed/**: Will hold processed data files after analysis.
- **src/**: Contains source code, including scripts for analyzing treebanks.
- **configs/**: Configuration files for project settings.
- **experiments/**: Files related to experiments conducted during the project.
- **results/**: Contains results from analyses, including dataset audits.
- **paper/**: Directory for papers or publications resulting from the project.

## Getting Started

1. Clone the repository to your local machine.
2. Navigate to the project directory.
3. Follow the instructions in the `.github/copilot-instructions.md` for setting up your development environment.

## Data Sources

Data sources are documented in `docs/data_sources.md`, including versioning information for cloned repositories.

## Usage

Run the `src/audit_treebanks.py` script to analyze .conllu files and generate statistics. Results will be saved in `results/dataset_audit.md`.

## Contributing

Contributions are welcome! Please refer to the project's guidelines in the documentation.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.