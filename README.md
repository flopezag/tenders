# DeepL Folder Translator

Python desktop/CLI tool to translate German file names and German documents to English or Spanish with the official DeepL Python library.

## Features

- Recursively scans a predefined or selected folder.
- Translates file names from German (`DE`) to English (`EN`, internally mapped to DeepL `EN-US`) or Spanish (`ES`) and writes a CSV preview report.
- Translates supported document files under a selected folder into `../English` or `../Spanish`, depending on the selected target language.
- Preserves subfolder structure in the language-specific output folder.
- Provides a Tkinter UI to select folders, choose `EN - English` or `ES - Spanish`, start translations, and review successes/errors.
- Generates clear per-file error messages for manual follow-up.
- Includes unit tests and GitHub Actions CI.

## Supported document formats

The project allows the file types listed by DeepL's document translation API, including `doc`, `docx`, `pptx`, `xlsx`, `pdf`, `html`, `txt`, `xlf/xliff`, `srt`, `jpg/jpeg`, and `png`.

> Important: DeepL may charge minimum character amounts for some document types and may reject files because of account quota, size limits, password protection, invalid formats, or unsupported content.

## Project structure

```text
.
├── .github/workflows/ci.yml
├── pyproject.toml
├── README.md
├── .env.example
├── src/deepl_folder_translator/
│   ├── cli.py
│   ├── config.py
│   ├── deepl_service.py
│   ├── document_translator.py
│   ├── filename_translator.py
│   ├── models.py
│   ├── scanner.py
│   └── ui.py
└── tests/
```

## How to get a DeepL API key

1. Create or log in to your DeepL account.
2. Subscribe to a DeepL API plan. DeepL API Free is usually enough for testing; DeepL API Pro is better for production workloads.
3. Open your account settings and find the API/authentication key section.
4. Copy the key.
5. Keep it secret. Do not commit it to GitHub.

Create a local `.env` file:

```bash
cp .env.example .env
```

Edit `.env`:

```env
DEEPL_AUTH_KEY=your-real-deepl-api-key
```

Alternatively, export it in your shell:

```bash
export DEEPL_AUTH_KEY="your-real-deepl-api-key"
```

On Windows PowerShell:

```powershell
$env:DEEPL_AUTH_KEY="your-real-deepl-api-key"
```

## Local setup

### 1. Clone the repository

```bash
git clone https://github.com/your-org/deepl-folder-translator.git
cd deepl-folder-translator
```

### 2. Create a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements-dev.txt
```

### 4. Configure DeepL

Create `.env` or set `DEEPL_AUTH_KEY` as shown above.

## Usage

### Launch the UI

```bash
deepl-folder-translator-ui
```

or:

```bash
deepl-folder-translator ui
```

In the UI:

1. Click **Browse...** and select the German source folder.
2. Select **EN - English** or **ES - Spanish** in **Target language**.
3. Click **Translate File Names Report** to generate a CSV preview report without renaming originals.
4. Click **Translate Documents** to translate supported documents into the sibling folder `../English` or `../Spanish`.
5. Review the output window for success/error details.

Example:

```text
/Projects/German/Bericht.docx
```

will be translated to something like:

```text
/Projects/English/Report.docx
```

If Spanish is selected, output goes to:

```text
/Projects/Spanish/Informe.docx
```

### CLI: translate file-name report

The predefined variable is in `src/deepl_folder_translator/cli.py`:

```python
PREDEFINED_FILE_NAME_FOLDER = Path("./German")
```

Run with the predefined folder, targeting English:

```bash
deepl-folder-translator names --target-lang EN
```

Run with the predefined folder, targeting Spanish:

```bash
deepl-folder-translator names --target-lang ES
```

Run with an explicit folder:

```bash
deepl-folder-translator names --folder ./German --target-lang ES --report translation_report_names.csv
```

This does **not** rename original files. It creates a CSV preview report with original paths and translated names.

### CLI: translate documents

```bash
deepl-folder-translator documents --folder ./German --target-lang EN --report translation_report_documents.csv
```

For Spanish:

```bash
deepl-folder-translator documents --folder ./German --target-lang ES --report translation_report_documents.csv
```

Output goes to `../English` when `--target-lang EN` is used, or `../Spanish` when `--target-lang ES` is used, relative to the selected folder.

## Error handling and manual follow-up

The UI and CSV reports show per-file errors. Common reasons include:

- Unsupported extension.
- DeepL quota exceeded.
- File too large for the current DeepL plan.
- Password-protected or corrupted document.
- Temporary DeepL API error.
- Network connectivity problem.

Manual actions:

1. Open the source file and confirm it is readable.
2. Convert unsupported files to a supported format such as DOCX, PDF, TXT, or HTML.
3. Remove password protection if allowed.
4. Check DeepL usage/quota in your account.
5. Retry only the failed files, or upload them manually to DeepL if necessary.

## Running tests

```bash
pytest
```

Tests use fake translators and do not call the live DeepL API.

Run linting:

```bash
ruff check .
```

## Deploying to another machine

### Option A: Git clone deployment

1. Install Python 3.10 or newer.
2. Clone the repository.
3. Create a virtual environment.
4. Install dependencies with `pip install -e .`.
5. Set `DEEPL_AUTH_KEY` in `.env` or as an environment variable.
6. Run `deepl-folder-translator-ui`.

### Option B: Zip deployment

1. Zip the project folder excluding `.venv`, `.env`, and generated reports.
2. Copy the zip to the target machine.
3. Extract it.
4. Follow the same local setup commands.
5. Create a new `.env` file on that machine.

### Option C: Build a wheel

```bash
python -m pip install build
python -m build
```

Copy the generated `.whl` file from `dist/` to the target machine, then install:

```bash
pip install deepl_folder_translator-0.1.0-py3-none-any.whl
```

Set `DEEPL_AUTH_KEY` and run:

```bash
deepl-folder-translator-ui
```

## GitHub Actions

The workflow in `.github/workflows/ci.yml` runs on pushes and pull requests. It installs the package, runs Ruff, and executes unit tests on Python 3.10, 3.11, and 3.12.

No DeepL API key is required for CI because tests mock external API calls.

## Security notes

- Never commit `.env`.
- Never hard-code your DeepL API key.
- Use GitHub repository secrets only if you later add integration tests that call DeepL.
- Be careful when translating confidential documents through any external API. Confirm your company policy and DeepL plan/data-processing terms before production use.
