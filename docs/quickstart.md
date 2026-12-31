[Forge AI](../README.md) / Local setup

# Run the guided comparison

Use a clean Python 3.12 environment and a laptop with room for PyTorch and the model files. The first model load needs internet access unless you supply a local copy. There is no hosted instance, paid plan or required API key.

## 1. Open the project folder

Download the repository using **Code → Download ZIP** and extract it. Open the directory that contains `ats9.py`, or use Git:

```bash
git clone https://github.com/MahatiShitole/forge-ai.git
cd forge-ai
```

## 2. Create an environment

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run ats9.py --server.address 127.0.0.1
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run ats9.py --server.address 127.0.0.1
```

To use CPU-only PyTorch on Linux, install the matching CPU wheel before installing the requirements. The recorded run used PyTorch 2.8.0+cpu. Stop the server with Ctrl+C.

## 3. Try the three views

1. **Guided example:** click **Compare examples**. Look for the 0.726 denial. First-time loading can take longer while the encoder downloads. If you already have a full [model snapshot](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41), set `FORGE_MODEL_PATH` to its local directory before starting the app.
2. **Job seeker:** paste the [sample job](evaluation.md) with the title on its own line. Save any one fictional excerpt as a UTF-8 TXT file and upload it. Choose **Compare text**. Inspect the closest passage. Changing the role clears the old comparison.
3. **Recruiter:** use the same job with three separate sample files. Choose **Compare text** and open each document in the queue. All three examples fall into the same band. Check what each actually claims.

Stop the server and run `python -m unittest -v` in the activated environment. On Windows, use `.\.venv\Scripts\python.exe -m unittest -v`. Tests use the same model and may trigger its first download.

## Input limits and privacy

- Use fictional files. The prototype is intended for a trusted local environment, not a public upload service. Do not enter real candidate information or confidential job descriptions.
- Accepts PDF with selectable text (unlocked, up to 20 pages), DOCX paragraphs and UTF-8 TXT. Limit: 4 MiB and 40,000 extracted characters per document. Up to 20 files in a batch.
- Local scoring runs in the Streamlit Python process. Files pass from your browser to that process. The application does not write a résumé database. The model weights are cached separately.
- Opening the LinkedIn link sends the first job-description line and India as search terms to LinkedIn. It does not share the uploaded résumé.
- **Optional Gemini:** leave it off to avoid remote inference. To enable, set `GEMINI_API_KEY` and `GEMINI_MODEL` locally using your environment or an untracked `.env`. Use a model available to your account. Never commit credentials. The send button names what will be sent to Google. Skills and edits use the job and résumé; interview questions use the job only. Provider charges may apply. Check every suggestion.
- If the upload fails, try plain UTF-8 text without columns, images or tables. If a role exceeds the model window, use only the core requirements and repeat for the remaining ones.

[See how comparison works](architecture.md) · [Inspect the guided test](evaluation.md)
