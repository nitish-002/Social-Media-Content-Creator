# Video Demo Script: Multi-Agent Social Media Content Creator

**Target Duration:** 5–8 Minutes

---

## 🕒 0:00 - 1:00: Introduction

**(Visual: Title slide with project name, your name, and a quick summary. Camera on you if possible, or screen showing the title slide.)**

**You:** 
"Hello everyone, my name is [Your Name], and I'm excited to present my project: the **Multi-Agent Social Media Content Creator**. 

If you're a content creator or a social media manager, you know that designing posts for multiple platforms takes a lot of time. What works on Twitter won't work on LinkedIn, and manually writing, formatting, and finding hashtags for each network is incredibly tedious. 

To solve this, I built a fully automated AI workflow using **LangGraph**, **LangChain**, and the **Groq API** (Llama 3.1). Instead of just using a single prompt on ChatGPT, my project uses a team of four independent, specialized AI 'Agents' that collaborate, write, review, and even *correct* each other's work before giving you the final result. 

Let's dive into how I built it."

---

## 🕒 1:00 - 3:30: Code Walkthrough

**(Visual: Open `multi_agent_system.py` in your IDE. Scroll smoothly as you talk through the following points.)**

**You:**
"Here is the main code behind the system. I built this using the **LangGraph** library, which allows me to define stateful, multi-actor applications. 

First, let's look at the **`ContentState`**. *(Highlight the `ContentState` class)*. This is the shared memory that gets passed around. Every time an agent finishes a task, it updates this state with its drafts, hashtags, or feedback.

The core of the project relies on **Four Specialized Agents**:

1. **The Strategy Agent:** Takes the user's raw topic and builds a target audience, angle, and core messaging.
2. **The Content Writer:** Looks at the strategy and generates the actual posts. Most importantly, it has hardcoded rules for each platform. For example, ensuring Twitter stays under 280 characters, while LinkedIn uses a professional tone with spaced-out paragraphs. 
3. **The Hashtag & SEO Agent:** Appends platform-specific hashtags, knowing Instagram needs about 20 tags while Facebook only needs 2. 
4. **The Quality Reviewer:** This is where the magic happens. *(Emphasize this part)*

If we scroll down to the graph building section *(Highlight the `workflow.add_conditional_edges` section)*, you'll see a **conditional edge**. 

When the Quality Reviewer looks at the drafts, it checks if they followed all formatting rules. If the reviewer finds an issue—like the Twitter post being too long—it outputs 'VERDICT: REVISE' along with feedback. The graph then **automatically loops back** into the Content Writer, forcing the LLM to rewrite the post based on the critique. Once it's approved, the graph finishes."

---

## 🕒 3:30 - 6:30: Live Demo

**(Visual: Switch to your browser showing the Streamlit UI.)**

**You:**
"Now, let's see it in action. I've built a sleek UI using **Streamlit**. 

On the left side, we have our settings. I'm going to drop in a Groq API key, which powers the ultra-fast Llama 3.1 model. 

For the topic, let's do: *'Launch of a new organic coffee brand targeting health-conscious millennials.'* 
I'll select all four platforms: Twitter, Instagram, LinkedIn, and Facebook, and click Generate.

*(Click Generate. While the spinner is running, quickly flip to your terminal to show the agents logging their progress like `-> Strategy Agent is analyzing...`, `-> Quality Reviewer...` etc.)*

You can see the agents running step-by-step in the background. If the reviewer rejects it, you'd briefly see it loop back for a revision.

*(Wait for the UI to display the final output)*

And here is the final output! 
- Notice the **Strategy section** at the top that anchors the content. 
- Look at the **Twitter post**: it's punchy, uses a great hook, and stays short. 
- But if we look at the **LinkedIn post**, the tone shifts completely. It's much more narrative-driven, focusing on the professional journey and the health benefits, exactly as instructed.
- Finally, all our **custom hashtags** were seamlessly generated and appended. It's totally ready to post!"

---

## 🕒 6:30 - 8:00: Key Learnings & Conclusion

**(Visual: Switch back to camera, or a clean slide with bullet points of your learnings.)**

**You:**
"Building this project taught me three massive lessons:

1. **The Power of Agentic Workflows:** Standard LLMs hallucinate or skip instructions. However, by breaking tasks apart—having one AI specifically write, and a completely different AI prompt specifically review—the quality of the output drastically improves.
2. **LangGraph's Conditional Logic:** Learning to implement 'cycles' where the AI can reflect and iterate on its own mistakes was an absolute game changer. It feels like real artificial reasoning.
3. **Prompt Engineering Restrictions:** It's tough to make LLMs output exact structured text reliably. I had to tightly format my system prompts so the Reviewer agent always output 'VERDICT: APPROVED' or 'VERDICT: REVISE', otherwise the python routing logic would break.

Overall, this system not only speeds up content creation by 10x, but proves how multi-agent architectures are the future of complex AI applications. 

Thank you so much for watching!"
