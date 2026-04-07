import os
from typing import TypedDict

import streamlit as st
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END


# ─────────────────────────────────────────────
# Shared State
# ─────────────────────────────────────────────

class ContentState(TypedDict):
    """
    Shared state dictionary passed between all agent nodes.
    Each agent reads from and writes to specific keys.
    """
    topic: str
    platforms: list
    strategy: str
    drafts: dict
    hashtags: dict
    review_feedback: str
    revision_count: int
    approved: bool
    final_output: str


# ─────────────────────────────────────────────
# Graph Builder
# ─────────────────────────────────────────────

def create_workflow(llm):

    # ── Agent 1: Research & Strategy ──────────────────────────────
    def strategy_agent_node(state: ContentState):
        print("-> Strategy Agent is analyzing topic and audience...")

        sys_msg = SystemMessage(content="""You are a social media strategist.
Analyze the given topic and return a strategy in this exact format:

AUDIENCE: <who this content targets>
TONE: <recommended tone, e.g. playful, professional, inspirational>
ANGLE: <the unique hook or content angle>
KEY POINTS:
- <point 1>
- <point 2>
- <point 3>""")

        user_msg = HumanMessage(content=f"""Topic: {state['topic']}
Platforms: {', '.join(state['platforms'])}

Produce the content strategy.""")

        state['strategy'] = llm.invoke([sys_msg, user_msg]).content
        return state

    # ── Agent 2: Content Writer ────────────────────────────────────
    def content_writer_node(state: ContentState):
        print("-> Content Writer Agent is drafting platform-specific posts...")

        platform_rules = {
            "twitter":   "Max 280 characters. Strong hook. End with a CTA or question. No hashtags.",
            "instagram": "Bold first line as hook. Use 2-3 emojis. Line breaks for readability. End with an engaging question.",
            "linkedin":  "Professional but personable. Story hook opening. Short paragraphs. 150-250 words. End with a question.",
            "facebook":  "Conversational and friendly. Relatable story or insight. End with a question. 100-200 words.",
        }

        feedback_section = ""
        if state.get("review_feedback") and state.get("revision_count", 0) > 0:
            feedback_section = f"\n\nREVISION NOTES TO ADDRESS:\n{state['review_feedback']}"

        drafts = {}
        for platform in state["platforms"]:
            rules = platform_rules.get(platform.lower(), "Write an engaging post for this platform.")

            sys_msg = SystemMessage(content=f"""You are an expert social media copywriter.
Strategy context:
{state['strategy']}

Write ONLY the post content. No labels or explanations.""")

            user_msg = HumanMessage(content=f"""Write a {platform} post about: {state['topic']}

Platform rules: {rules}{feedback_section}""")

            drafts[platform] = llm.invoke([sys_msg, user_msg]).content.strip()

        state['drafts'] = drafts
        return state

    # ── Agent 3: Hashtag & SEO ─────────────────────────────────────
    def hashtag_seo_node(state: ContentState):
        print("-> Hashtag & SEO Agent is generating hashtags...")

        hashtag_rules = {
            "twitter":   "5-7 hashtags, mix trending and niche",
            "instagram": "20-25 hashtags, mix of popular (1M+), medium (100K-1M), and niche (<100K)",
            "linkedin":  "3-5 professional industry-relevant hashtags",
            "facebook":  "2-3 hashtags maximum, only the most relevant",
        }

        hashtags = {}
        for platform in state["platforms"]:
            rules = hashtag_rules.get(platform.lower(), "5 relevant hashtags")

            sys_msg = SystemMessage(content="You are a social media SEO specialist. Return ONLY hashtags on one line, space-separated. No explanations.")

            user_msg = HumanMessage(content=f"""Topic: {state['topic']}
Platform: {platform}
Rules: {rules}

Generate hashtags now.""")

            hashtags[platform] = llm.invoke([sys_msg, user_msg]).content.strip()

        state['hashtags'] = hashtags
        return state

    # ── Agent 4: Quality Reviewer ──────────────────────────────────
    def quality_reviewer_node(state: ContentState):
        print("-> Quality Reviewer Agent is checking content...")

        # Force approve after 2 revision attempts
        if state.get("revision_count", 0) >= 2:
            print("   Max revisions reached. Approving content.")
            state['approved'] = True
        else:
            drafts_text = "\n\n".join(
                f"--- {p.upper()} ---\n{d}" for p, d in state['drafts'].items()
            )

            sys_msg = SystemMessage(content="""You are a strict content quality reviewer.
Review the posts and respond in EXACTLY this format:

VERDICT: APPROVED
(if all posts are good and no changes needed)

OR:

VERDICT: REVISE
ISSUES:
- <specific issue with platform name>
INSTRUCTIONS:
- <what to fix>""")

            user_msg = HumanMessage(content=f"""Topic: "{state['topic']}"

Strategy:
{state['strategy']}

DRAFTS:
{drafts_text}

Check for: tone consistency, platform format/length, grammar, CTA presence, brand safety.""")

            review = llm.invoke([sys_msg, user_msg]).content.strip()

            if "VERDICT: APPROVED" in review:
                state['approved'] = True
                state['review_feedback'] = ""
            else:
                state['approved'] = False
                state['review_feedback'] = review
                state['revision_count'] = state.get('revision_count', 0) + 1

        # If approved, build final formatted output
        if state['approved']:
            output_parts = [f"## Social Media Content — {state['topic']}\n"]
            output_parts.append(f"**Strategy:**\n{state['strategy']}\n\n---")

            for platform in state['platforms']:
                post = state['drafts'].get(platform, "")
                tags = state['hashtags'].get(platform, "")
                output_parts.append(f"\n### {platform.upper()}\n{post}\n\n**Hashtags:** {tags}\n\n---")

            state['final_output'] = "\n".join(output_parts)

        return state

    # ── Conditional Edge ───────────────────────────────────────────
    def route_after_review(state: ContentState) -> str:
        return "approved" if state.get("approved") else "revise"

    # ── Build Graph ────────────────────────────────────────────────
    workflow = StateGraph(ContentState)

    workflow.add_node("strategy_agent",   strategy_agent_node)
    workflow.add_node("content_writer",   content_writer_node)
    workflow.add_node("hashtag_seo",      hashtag_seo_node)
    workflow.add_node("quality_reviewer", quality_reviewer_node)

    workflow.add_edge(START,             "strategy_agent")
    workflow.add_edge("strategy_agent",  "content_writer")
    workflow.add_edge("content_writer",  "hashtag_seo")
    workflow.add_edge("hashtag_seo",     "quality_reviewer")

    workflow.add_conditional_edges(
        "quality_reviewer",
        route_after_review,
        {
            "approved": END,
            "revise":   "content_writer"   # loops back with feedback
        }
    )

    return workflow.compile()


# ─────────────────────────────────────────────
# Streamlit UI
# ─────────────────────────────────────────────

def main():
    st.set_page_config(page_title="AI Social Media Content Creator", page_icon="📱")

    st.title("📱 Multi-Agent Social Media Content Creator")
    st.markdown(
        "Enter your topic and our team of AI agents — **Strategist, Content Writer, "
        "Hashtag SEO Specialist, and Quality Reviewer** — will generate ready-to-post "
        "content for every platform you choose."
    )

    with st.sidebar:
        groq_api_key = st.text_input(
            "Groq API Key (required)",
            type="password",
            help="Get your free key at console.groq.com"
        )

        st.header("Content Settings")

        topic = st.text_area(
            "What do you want to post about?",
            "Launch of a new organic coffee brand targeting health-conscious millennials",
            height=100
        )

        st.markdown("**Select platforms:**")
        col1, col2 = st.columns(2)
        with col1:
            use_twitter   = st.checkbox("Twitter / X",  value=True)
            use_instagram = st.checkbox("Instagram",     value=True)
        with col2:
            use_linkedin  = st.checkbox("LinkedIn",      value=True)
            use_facebook  = st.checkbox("Facebook",      value=True)

        generate_btn = st.button("✨ Generate Content", type="primary")

    if generate_btn:
        if not groq_api_key:
            st.error("Please enter a valid Groq API Key in the sidebar.")
            return

        if not topic.strip():
            st.error("Please enter a topic or description.")
            return

        platforms = []
        if use_twitter:   platforms.append("twitter")
        if use_instagram: platforms.append("instagram")
        if use_linkedin:  platforms.append("linkedin")
        if use_facebook:  platforms.append("facebook")

        if not platforms:
            st.error("Please select at least one platform.")
            return

        initial_state = ContentState(
            topic=topic.strip(),
            platforms=platforms,
            strategy="",
            drafts={},
            hashtags={},
            review_feedback="",
            revision_count=0,
            approved=False,
            final_output=""
        )

        with st.spinner("AI Agents are working on your content..."):
            try:
                llm = ChatGroq(
                    model="llama-3.1-8b-instant",
                    temperature=0.7,
                    api_key=groq_api_key
                )
                app = create_workflow(llm)
                final_state = app.invoke(initial_state)

                st.success("Content generated successfully!")

                revisions = final_state.get("revision_count", 0)
                if revisions > 0:
                    st.info(f"The Quality Reviewer requested {revisions} revision(s) — content was refined automatically.")

                st.markdown(final_state.get("final_output", "No output generated."))

            except Exception as e:
                st.error(f"An error occurred: {e}")


if __name__ == "__main__":
    main()