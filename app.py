import os
import csv
import io
import json
from datetime import datetime, timedelta
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Automated Content Creation & Scheduling Agent", page_icon="🤖", layout="centered")

st.title("🤖 Automated Content Creation & Scheduling Agent")
st.write("Enter a topic, generate social-media content, create a simple video, and prepare a publishing schedule.")

# -------------------- Content generation --------------------
def make_content(topic: str, platform: str, tone: str, audience: str, api_key: str):
    """Use Gemini when an API key is supplied; otherwise use a reliable demo template."""
    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            prompt = f"""
Create a social media post for this topic: {topic}
Platform: {platform}
Tone: {tone}
Target audience: {audience}

Return valid JSON only, with these keys:
caption (2-4 sentences), hashtags (array of 5-8 strings without #),
short_script (a 20-30 second video narration), call_to_action (one short sentence).
Do not include markdown fences.
"""
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt
            )
            raw = response.text.strip()
            raw = raw.replace("```json", "").replace("```", "").strip()
            data = json.loads(raw)
            return data, "Generated with Gemini AI"
        except Exception as exc:
            st.warning(f"Gemini could not be used ({exc}). Showing demo content instead.")
    clean_topic = topic.strip().rstrip(".")
    data = {
        "caption": (
            f"Want to learn more about {clean_topic}? Here are a few useful ideas to help you get started. "
            f"Save this post and share it with someone who may find it helpful!"
        ),
        "hashtags": [
            clean_topic.replace(" ", "").replace("#", ""),
            "LearnSomethingNew", "DailyTips", "ContentCreation", "ExploreMore"
        ],
        "short_script": (
            f"Hello everyone! Today we are talking about {clean_topic}. "
            "First, understand the basics. Next, try the idea step by step. "
            "Finally, practice and share what you learned. Follow for more helpful content!"
        ),
        "call_to_action": "Follow for more tips and share your thoughts in the comments."
    }
    return data, "Generated with built-in demo template (add a Gemini API key for AI generation)"

# -------------------- Video creation --------------------
def create_video(script: str, output_path: str):
    """Create a simple vertical MP4 with text slides using MoviePy."""
    from moviepy import TextClip, ColorClip, CompositeVideoClip, concatenate_videoclips

    phrases = [p.strip() for p in script.replace("!", ".").split(".") if p.strip()]
    phrases = phrases[:5] or ["Your content video"]
    clips = []
    for phrase in phrases:
        background = ColorClip(size=(720, 1280), color=(28, 31, 48), duration=3)
        text = TextClip(
            text=phrase,
            font_size=48,
            color="white",
            size=(620, 900),
            method="caption",
            text_align="center"
        ).with_position("center").with_duration(3)
        clips.append(CompositeVideoClip([background, text]))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(output_path, fps=24, codec="libx264", audio=False, logger=None)
    return output_path

# -------------------- User interface --------------------
with st.form("content_form"):
    topic = st.text_input("Enter your content topic", placeholder="e.g. How to Cook Chicken Biryani")
    platform = st.selectbox("Select social media platform", ["Instagram", "YouTube Shorts", "X (Twitter)", "Facebook"])
    tone = st.selectbox("Choose writing tone", ["Friendly", "Professional", "Educational", "Funny"])
    audience = st.text_input("Target audience", value="General audience")
    schedule_date = st.date_input("Publishing date")
    schedule_time = st.time_input("Publishing time")
    submitted = st.form_submit_button("Generate content")

if submitted:
    if not topic.strip():
        st.error("Please enter a topic first.")
    else:
        api_key = os.getenv("GEMINI_API_KEY", "")
        with st.spinner("Creating your content..."):
            result, generation_note = make_content(topic, platform, tone, audience, api_key)
        st.session_state["content"] = result
        st.session_state["topic"] = topic
        st.session_state["platform"] = platform
        st.session_state["schedule_date"] = str(schedule_date)
        st.session_state["schedule_time"] = str(schedule_time)
        st.session_state["generation_note"] = generation_note

if "content" in st.session_state:
    result = st.session_state["content"]
    st.divider()
    st.subheader("✅ Generated content")
    st.caption(st.session_state["generation_note"])
    st.markdown("**Caption**")
    st.write(result.get("caption", ""))
    st.markdown("**Hashtags**")
    st.write(" ".join("#" + tag.lstrip("#") for tag in result.get("hashtags", [])))
    st.markdown("**Short video script**")
    st.write(result.get("short_script", ""))
    st.markdown("**Call to action**")
    st.write(result.get("call_to_action", ""))

    if st.button("Save content and schedule as CSV"):
        row = {
            "topic": st.session_state["topic"],
            "platform": st.session_state["platform"],
            "caption": result.get("caption", ""),
            "hashtags": " ".join("#" + tag.lstrip("#") for tag in result.get("hashtags", [])),
            "script": result.get("short_script", ""),
            "publish_date": st.session_state["schedule_date"],
            "publish_time": st.session_state["schedule_time"],
            "status": "Scheduled - ready for manual publishing"
        }
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=row.keys())
        writer.writeheader()
        writer.writerow(row)
        st.download_button(
            "Download publishing schedule CSV",
            data=output.getvalue(),
            file_name="content_schedule.csv",
            mime="text/csv"
        )

    if st.button("Create a simple vertical MP4 video"):
        try:
            with st.spinner("Creating video..."):
                os.makedirs("outputs", exist_ok=True)
                video_path = "outputs/generated_content.mp4"
                create_video(result.get("short_script", ""), video_path)
            with open(video_path, "rb") as video_file:
                st.video(video_file.read())
                st.download_button(
                    "Download MP4 video",
                    data=open(video_path, "rb").read(),
                    file_name="generated_content.mp4",
                    mime="video/mp4"
                )
        except Exception as exc:
            st.error(
                "Video creation failed. Check that MoviePy and FFmpeg are installed. "
                f"Technical detail: {exc}"
            )

st.divider()
st.info(
    "Note: This starter project generates content, a simple text-based video, and a schedule CSV. "
    "It does not publish automatically to Instagram, YouTube, or X. Automatic publishing requires "
    "each platform's approved API, app credentials, and permission."
)
