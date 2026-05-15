# AI Usage

> **Instructions:** Copy this file, rename it to `AI_USAGE.md`, and fill in each section below. Keep it short and honest — this should take 10–15 minutes. We'll discuss it in the follow-up interview.

---

## AI Tools I Used

Check all that apply and note the specific models if relevant (e.g., GPT-4, Claude Sonnet 4.5):

- [ ] ChatGPT — model: 5.5 Extended
- [ ] Claude — model: Opus 4.7
- [ ] GitHub Copilot
- [ ] Cursor
- [ ] Other: ___________

---

## 2–3 Example Prompts I Used

For each example, paste the prompt you gave and describe what happened.

### Example 1

**Prompt I gave:**
```
    Can you rank all the major irregularities by impact that you find in these
        datasets and anything that looks interesting based off of
        expected sales and what the README shows?
```

**What the AI generated:**
    The AI generated multiple insights on problems that should be focused on the dataset. Some were definitely worth looking at, like finding that alot of customers+product orders did not have a matching active contract. Some others it generated meaningless problems, such as pointing out that one company had a marginally higher cancellation rate, but did not give any ways to show it or even why it was meanginful.

**What I did with it:**
- [ ] Kept as-is
- [+] Modified it (see below)
- [ ] Discarded it

**Why I chose that:**
    I kept the contract coverage gap finding because it had enough impact to significantly change any current plans, whereas for ranking companies by cancellation rate, if it isn't a meaningful gap then one company is going to have the highest rate regardless, and it isn't worth the time to include.

---

### Example 2

**Prompt I gave:**
```
    One of the points you gave was that Sigma had a 1.37 million dollar margin leak. This sounds inflated. Can you double check to see if you're missing something?
```

**What the AI generated:**
    The AI reinforced that Sigma had customers paying well below contract and that it was a worthy point. When I double checked, I'd found that there was a tier-based matching system, and Sigma was undercharging but the AI overestimated by 19x. I had the AI modify the tables based on the new information.

**What I did with it:**
- [ ] Kept as-is
- [x] Modified it (see below)
- [ ] Discarded it

**Why I chose that:**
    If I had blindly accepted what AI told me, I'd be missing the point that Sigma was ordering in higher quantities so it was on a lower tier than the other companies. Although the compliance score didn't require us to consider tiers, I had the AI modify it so that the tiers were a part of the equation.

---

### Example 3 (optional but recommended)

**Prompt I gave:**
```
    Give me your reccomendation on how to represent duplicate and Test accounts for our goals.
```

**What the AI generated:**
    The AI wanted to silently drop all duplicate and Test accounts without specifying. Especially the test accounts, since they accounted for a decent chunk of measured revenue. I made the decision to instead drop them from the overall calculated revenue, however mention the numerical details in the sidebar, so anyone inspecting can see exactly what was dropped.

**What I did with it:**
- [ ] Kept as-is
- [x] Modified it (see below)
- [ ] Discarded it

**Why I chose that:**
    Silently dropping those type of accounts would've hidden insights into the dataset, however including them would've inflated revenue. So I decided between the best of both worlds and to drop them but include dropped statistics in the sidebar.

---

## Where AI Was Most Helpful

In my case, AI did most of the coding, including the Streamlit boilerplate, the CSS, and the chart configurations. It was super helpful in helping my ideas come to life in an efficient manner without me needing to dive deep into the code most of the time which would've taken me much longer.

---

## Where AI Fell Short (or Where I Had to Think)

Almost all of the decisions on what to include or exclude, as well as what would be good for business was all me. Originally the AI wanted to include 15 blocks in 1 section, which is alot of jargon. In fact, something AI likes to do is include too much information, most of which is redundant. Also prioritizing which information had more impact and worth mentioning was also me.

---

## Anything AI Gave Me That I Chose NOT to Use (Optional)

The AI included multiple insights, such as Saturday is the busiest day (one of the rejected blocks in the 15 blocks before), or implementing an AI chatbot using a gemini API wrapper, which isn't gauranteed to be accurate and doesn't really add anything on top of the current insights. I decided to go with something minimalistic but something that shows so much. There was a lot more information I excluded which I say in the top chats as well.
