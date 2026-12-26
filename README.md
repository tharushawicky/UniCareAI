# UniCare AI

Local preliminary student guidance for KDU undergraduates. This coursework prototype can make mistakes. Confirm programme-specific decisions with the faculty. Use fictional questions and omit personal identifiers.

![Local architecture](docs/UniCare_architecture.png)

## Run on Windows with PowerShell

Install Python 3.12 and Ollama. Start the Ollama application. From the project root run the commands below. The first two downloads require internet access.

~~~powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
ollama list
py -3.12 -m venv venv312
.\venv312\Scripts\python.exe -m pip install -r requirements.txt
~~~

Place permitted PDFs in data/academic, data/university, data/support and data/wellbeing. Keep original file names aligned with the ontology. The 2024 degree regulation page mapping depends on the exact PDF edition. An empty data folder cannot reproduce the results. See the report for the source inventory. Build once and repeat after changes to source documents or ontology definitions as appropriate.

~~~powershell
.\venv312\Scripts\python.exe build_ontology.py
.\venv312\Scripts\python.exe vector_store.py
.\venv312\Scripts\python.exe -m streamlit run app.py
~~~

Ask “How is GPA calculated?” and expand the source and ontology panels. Ask “What happens if I repeat an exam?” and supply a fictional faculty, intake and category when prompted. The calculator uses credit weighting and does not determine programme-specific eligibility.

## Inspect and evaluate

Run in a second terminal from the project root.

~~~powershell
.\venv312\Scripts\python.exe ontology_handler.py
# Type exit when done
.\venv312\Scripts\python.exe evaluate_chatbot.py
~~~

Inspect the local CSV and HTML in tests. Compare claims with retrieved passages. Timings include fast safety and template routes. Do not publish raw outputs or student records. Check the reviewed results for identifying details before sharing.

## Implementation

The ontology links concerns to related topics, guidance documents and referral categories. Hybrid retrieval combines keyword and embedding ranks. The enhanced pipeline can answer using validated excerpts, a calculation template or locally generated text. Safety checks can stop retrieval. The diagram describes the chat path. The separate GPA calculator uses arithmetic.

## Credits

Python, Streamlit, Ollama, Meta Llama 3.2, Nomic Embed Text, ChromaDB, RDFLib, pypdf and Protégé. Source materials include KDU regulations and NHS exam stress guidance. AI assistance supported implementation, troubleshooting, evaluation review and documentation. Verify reuse permissions before distributing any materials.
