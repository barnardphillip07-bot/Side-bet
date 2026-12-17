/**
 * Session-only Study Buddy development activities for ages 12-15.
 * These are authored learning prompts, not diagnosis, counselling or mastery assessments.
 */

export const DEVELOPMENT_PATHWAYS = Object.freeze({
  boys: Object.freeze({
    label: "Boys' pathway",
    framing: "Build capability, responsibility, emotional awareness and dependable leadership. Strength is shown through sound judgement, care, courage and respect—not dominance or hiding feelings.",
    reflection: "Where did you show responsibility, respect or courage? What could you do differently next time?"
  }),
  girls: Object.freeze({
    label: "Girls' pathway",
    framing: "Build confidence, practical capability, self-advocacy and opportunity. You choose your interests and level of challenge; no activity assumes what girls enjoy, need or can do.",
    reflection: "Where did you use your judgement or speak up for what mattered? What capability would you like to practise next?"
  }),
  shared: Object.freeze({
    label: "Shared and inclusive pathway",
    framing: "Build the same core capabilities through an inclusive pathway. No gender or identity choice is needed, and every learner can choose examples and challenge that fit their circumstances.",
    reflection: "What did you learn about your choices and responsibilities? What would you like to practise next?"
  })
});

export const DEVELOPMENT_AGE_BANDS = Object.freeze(["12-13", "14-15"]);

export const DEVELOPMENT_FOCI = Object.freeze([
  Object.freeze({ id: "learning-and-research", label: "Learning and research" }),
  Object.freeze({ id: "judgement-and-decisions", label: "Independent judgement and decisions" }),
  Object.freeze({ id: "practical-independence", label: "Practical independence" }),
  Object.freeze({ id: "relationships-and-boundaries", label: "Healthy relationships and boundaries" }),
  Object.freeze({ id: "resilience-and-help-seeking", label: "Resilience and help-seeking" }),
  Object.freeze({ id: "financial-and-digital-literacy", label: "Financial and digital literacy" }),
  Object.freeze({ id: "leadership-and-contribution", label: "Leadership and contribution" })
]);

const ACTIVITIES = {
  "12-13": {
    "learning-and-research": {
      title: "Check a claim before relying on it",
      objective: "Ask a useful question and check whether a source supports the claim it makes.",
      model: "A confident statement is not automatically reliable. Check who made it, when it was published, what evidence is provided and whether that evidence supports the exact claim.",
      practise: "Compare two short explanations of a science or history fact. One identifies its author, date and evidence; the other gives no source. Decide what you can reasonably rely on and what remains uncertain.",
      demonstrate: "Explain a three-part source check: who created it, what evidence it gives, and whether the evidence supports the claim. Identify one question you would still investigate.",
      reflect: "Which part of the source check changed your view? What information would make you more confident?",
      transfer: "Use the same checks on a different school topic. Do not assume a familiar website is correct without checking the particular page."
    },
    "judgement-and-decisions": {
      title: "Pause, think and choose responsibly",
      objective: "Recognise pressure, consider consequences and make a decision that respects other people.",
      model: "A useful decision pause asks: what do I know, who could be affected, what might happen next, and who could help? You do not have to join in just because a group expects it.",
      practise: "A group chat is sharing an embarrassing screenshot of another person. Consider privacy, possible harm and the choices available before deciding what to do.",
      demonstrate: "Describe a respectful response, one reason for it and one trusted adult you could approach if the situation became unsafe or continued.",
      reflect: "What pressure did you notice? Which value or responsibility guided your decision?",
      transfer: "Apply the same pause to a different online or face-to-face situation where friends disagree."
    },
    "practical-independence": {
      title: "Plan and prepare for a day out",
      objective: "Organise a simple task by checking needs, time, cost and practical constraints.",
      model: "Good preparation starts with the purpose, destination, timing, weather, agreed budget and essential items. Check plans with the responsible adult rather than guessing about safety or transport.",
      practise: "Plan what a small group needs for a supervised day activity within an example $25 shared budget. Compare prices, make a list and leave a small allowance for an unexpected need.",
      demonstrate: "Present a clear checklist, simple budget and timetable. Explain which decisions need an adult's confirmation.",
      reflect: "What did you nearly overlook? How did planning reduce avoidable problems?",
      transfer: "Use the same planning method for a different activity, such as a sports day, excursion or family task."
    },
    "relationships-and-boundaries": {
      title: "Respect boundaries and ask for help",
      objective: "Practise respectful communication and recognise when a concern should not be kept secret.",
      model: "Healthy relationships allow people to say no, change their mind and ask for help. A private confidence is different from a secret that leaves someone unsafe, frightened or pressured.",
      practise: "A friend asks you to promise not to tell anyone about something that makes you worried. Practise a kind response that does not promise unsafe secrecy.",
      demonstrate: "Give an example of a respectful boundary statement and name a trusted adult who could help with a safety concern.",
      reflect: "How can you be supportive without taking responsibility for a problem that needs adult help?",
      transfer: "Use a clear, respectful boundary in a different everyday situation, such as sharing belongings, time or messages."
    },
    "resilience-and-help-seeking": {
      title: "Turn a setback into a next step",
      objective: "Break a difficult task into manageable actions and ask for specific help when needed.",
      model: "A setback is information, not a permanent label. Pause, identify the part that is difficult, try one manageable step and ask a clear question if you are stuck.",
      practise: "You have tried a new maths or practical skill several times and it still feels difficult. Identify what you understand, what is confusing and one small next attempt.",
      demonstrate: "Make a three-step plan and write a specific help question, such as asking someone to explain one step rather than asking them to do the task.",
      reflect: "Which strategy helped you continue? When would taking a break or asking an adult be the wiser choice?",
      transfer: "Use the same approach on a different learning or team activity."
    },
    "financial-and-digital-literacy": {
      title: "Make a simple budget and stay safe online",
      objective: "Separate needs from wants, compare costs and protect personal and account information.",
      model: "A budget makes choices visible. Compare the full cost, not just the advertised price, and never share passwords, verification codes or payment details in response to an unexpected message.",
      practise: "Plan a class activity using an example $20 allowance. List essential costs, compare two options and decide what to do if the total is too high.",
      demonstrate: "Show a simple total, explain one trade-off and identify two details you would check before trusting an online offer.",
      reflect: "Which cost or online risk was easiest to miss? What would you check before acting?",
      transfer: "Apply the same comparison to a different purchase or online offer with an adult's guidance."
    },
    "leadership-and-contribution": {
      title: "Help a team make a positive contribution",
      objective: "Share responsibility, include others and complete a small agreed task.",
      model: "Leadership is not controlling others. It includes listening, making roles clear, noticing who has not been included and following through on commitments.",
      practise: "Your group wants to improve a shared classroom or community space. Agree on one achievable change, simple roles and how everyone can contribute safely.",
      demonstrate: "Explain the goal, who is doing each task, how the group will check progress and when an adult's permission is needed.",
      reflect: "Whose ideas were included? What did you do when the group had different opinions?",
      transfer: "Use the same team approach in a sport, club, family or community activity."
    }
  },
  "14-15": {
    "learning-and-research": {
      title: "Evaluate evidence and explain uncertainty",
      objective: "Compare sources, identify the evidence behind a claim and communicate what is and is not established.",
      model: "Check authorship, date, purpose, method and primary evidence. Corroborate important claims with an independent source and distinguish observation from interpretation.",
      practise: "Two sources disagree about a current science or social topic. Compare their evidence, identify whether either relies on an original study or dataset, and list what you would need to check next.",
      demonstrate: "Give a short evidence summary with the strongest supported point, one limitation and one unresolved question. Do not force a conclusion where the sources conflict.",
      reflect: "Did you change your view? Which evidence mattered most, and what could still be wrong?",
      transfer: "Apply the same method to a different subject assignment or practical project, preserving links and source dates."
    },
    "judgement-and-decisions": {
      title: "Make a considered decision under pressure",
      objective: "Assess options, short- and long-term consequences, responsibilities and the need for advice.",
      model: "Separate facts, assumptions and social pressure. Consider who is affected, whether the choice can be reversed, and what advice or support is appropriate before acting.",
      practise: "A friend asks you to share a provocative claim about another person before it has been checked. Compare the options, likely consequences and ways to avoid escalating harm.",
      demonstrate: "Set out the decision you would make, the evidence or values behind it, and what new information would cause you to reconsider.",
      reflect: "Which consequence was easiest to overlook? How did you separate your judgement from group pressure?",
      transfer: "Use the same framework for a team, study, work-experience or online decision."
    },
    "practical-independence": {
      title: "Manage a week of competing commitments",
      objective: "Plan time, resources and responsibilities while leaving room for change.",
      model: "A realistic plan includes fixed commitments, travel or preparation time, priorities, rest and a buffer. A plan that depends on every task going perfectly is fragile.",
      practise: "Create a sample weekly schedule balancing study, sport or hobbies, family responsibilities and a part-time commitment. Identify clashes and decide what can be adjusted.",
      demonstrate: "Present a weekly plan with priorities, realistic time estimates and at least one contingency. Explain which commitments need agreement with family or another responsible adult.",
      reflect: "Was your plan realistic? What did you need to reduce, renegotiate or ask for help with?",
      transfer: "Use the same planning method for an assessment period, event or longer-term personal project."
    },
    "relationships-and-boundaries": {
      title: "Communicate clearly and maintain boundaries",
      objective: "State expectations respectfully, respond to pressure and recognise when an adult or service should become involved.",
      model: "A healthy boundary is clear, proportionate and respectful. You can disagree without humiliation, and you do not have to accept pressure, threats or unwanted sharing of private material.",
      practise: "In a group project, one person repeatedly expects you to do their work and sends demanding messages late at night. Plan how to address the issue and when to involve a teacher or trusted adult.",
      demonstrate: "Draft a short, calm boundary statement, a practical next step and an escalation route if the behaviour continues or becomes threatening.",
      reflect: "How did you balance respect for the other person with responsibility for your own wellbeing and work?",
      transfer: "Use the same communication structure in a different friendship, team or workplace scenario."
    },
    "resilience-and-help-seeking": {
      title: "Recover, review and seek the right support",
      objective: "Respond constructively to a setback without treating one result as a judgement of personal ability.",
      model: "Review what happened, separate controllable factors from external ones, select one adjustment and identify who can give useful support. Rest and asking for help are valid strategies.",
      practise: "A project or assessment did not go as planned. Identify what the result tells you, what it does not tell you and what can be changed before the next attempt.",
      demonstrate: "Create a recovery plan with one immediate action, one longer-term adjustment and one specific support request.",
      reflect: "What is within your control? What would be unhelpful to blame yourself for?",
      transfer: "Apply the review-and-adjust method to another challenge, and check whether the adjustment helped."
    },
    "financial-and-digital-literacy": {
      title: "Understand costs, contracts and online risks",
      objective: "Compare total costs, identify recurring commitments and recognise common digital pressure tactics.",
      model: "Look beyond a headline price. Check recurring fees, cancellation terms, data requests, permissions and whether a message creates false urgency. Seek trusted adult advice before entering a contract or payment commitment.",
      practise: "Compare two fictional phone or streaming plans. Calculate the cost over six months, identify renewal conditions and decide what questions remain before choosing.",
      demonstrate: "Present the total cost, the key terms, a possible risk and a reasoned choice. Never enter real account or payment details in this exercise.",
      reflect: "Which detail changed the comparison? How could urgency or social pressure distort the decision?",
      transfer: "Use the same checklist to assess a different subscription, online offer or first-job budget with appropriate adult guidance."
    },
    "leadership-and-contribution": {
      title: "Design and lead a small useful project",
      objective: "Turn an idea into a safe, achievable project with shared roles and observable results.",
      model: "Useful leadership starts with a real need, a clear outcome, consultation, realistic resources, consent and a review. The goal is contribution, not attention or control.",
      practise: "Design a two-week project that improves a school or local shared space. Use an example $50 budget, identify who needs to approve it and plan how participants can contribute voluntarily.",
      demonstrate: "Present the goal, timeline, responsibilities, budget, safety/permission checks and one measure of whether the project helped.",
      reflect: "Who benefits? Whose permission or perspective is needed? How will you respond to feedback?",
      transfer: "Use the project plan for a different community, sporting, creative or family contribution."
    }
  }
};

export function developmentResponseRequirement(stageIndex) {
  if (stageIndex === 3) return Object.freeze({ minLength: 30, purpose: "demonstration" });
  if (stageIndex === 5) return Object.freeze({ minLength: 30, purpose: "transfer" });
  return null;
}

export function isDevelopmentResponseReady(stageIndex, response) {
  const requirement = developmentResponseRequirement(stageIndex);
  return !requirement || String(response ?? "").trim().length >= requirement.minLength;
}

export function createDevelopmentActivity({ pathway, ageBand, focus } = {}) {
  const selectedPathway = DEVELOPMENT_PATHWAYS[pathway];
  if (!selectedPathway) throw new Error("Choose a supported development pathway.");
  if (!DEVELOPMENT_AGE_BANDS.includes(ageBand)) throw new Error("Choose the 12–13 or 14–15 learning cohort.");
  const selectedActivity = ACTIVITIES[ageBand]?.[focus];
  if (!selectedActivity) throw new Error("Choose a supported development focus.");

  return {
    pathway,
    pathwayLabel: selectedPathway.label,
    pathwayFraming: selectedPathway.framing,
    pathwayReflection: selectedPathway.reflection,
    ageBand,
    focus,
    ...selectedActivity,
    stages: [
      { label: "Goal", content: selectedActivity.objective },
      { label: "Learn and model", content: selectedActivity.model },
      { label: "Practise", content: selectedActivity.practise },
      { label: "Demonstrate", content: selectedActivity.demonstrate },
      { label: "Reflect", content: selectedActivity.reflect + " " + selectedPathway.reflection },
      { label: "Transfer", content: selectedActivity.transfer }
    ],
    assessmentBoundary: "This is a guided learning activity, not a score, diagnosis, counselling service or mastery assessment. No response is recorded or saved. For a concern involving safety, coercion or abuse, stop and speak with a trusted adult or appropriate local support. If anyone is in immediate danger, contact local emergency services now. Do not share identifying details here."
  };
}