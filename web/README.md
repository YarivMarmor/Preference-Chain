# Streamlit web preview
Deploy branch `streamlit-web-preview`, main file `web/streamlit_app.py`, Python 3.12. No secrets required.
Run locally: `pip install -r web/requirements.txt`, `streamlit run web/streamlit_app.py`.
Test: `python -m unittest discover -s web -p test_web.py`.
The original v0.2.1 numerical engine is unchanged; manual/UTF-8 or CP1252 TXT/CSV inputs, reference example, CSV results and rank chart are supported. Cloud limit: 2,000 alternatives, 100 KB upload per ranking. Research preview; complete workbook validation is outstanding. Use nonsensitive data.
