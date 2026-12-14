# Automated Content Creation & Scheduling Agent

A beginner-friendly Python project based on the examples in the supplied screenshots. It:
1. Accepts a topic, platform, tone, audience, date, and time.
2. Generates a caption, hashtags, a short video script, and a call to action.
3. Uses Google Gemini when `GEMINI_API_KEY` is configured; otherwise it runs in demo mode.
4. Exports the post and publishing date/time to a CSV schedule.
5. Can create a simple vertical text-slide MP4 video.

## Run it in GitHub Codespaces

1. Create a new GitHub repository and upload these project files.
2. Open the repository, select **Code → Codespaces → Create codespace on main**.
3. In the Codespaces terminal, run:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py --server.address 0.0.0.0
   ```

4. When Codespaces asks to open the forwarded port, open port **8501**.
5. Enter a topic such as `How to Cook Chicken Biryani`, select a platform and schedule, then click **Generate content**.
6. Use **Save content and schedule as CSV** to download the schedule.
7. Optionally click **Create a simple vertical MP4 video** to create and download a basic video.

## Enable Gemini AI (optional)

1. Create a Gemini API key in Google AI Studio.
2. In Codespaces, open **Settings → Secrets and variables → Codespaces** and add:
   - Name: `GEMINI_API_KEY`
   - Value: your API key
3. Restart the Codespace and run the app again.

Do not commit `.env` or API keys to GitHub.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Important scope

This is a working starter/MVP, not a full autopublisher. It does not scrape Reddit or automatically post to social platforms. Real publishing requires official platform APIs, developer applications, OAuth credentials, and compliance with each platform's rules. Add those integrations only after the content-generation and scheduling workflow is working.
