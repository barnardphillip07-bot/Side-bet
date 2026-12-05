/**
 * Authenticated Study Buddy persistence boundary.
 * Learner progress is private to its owner; no mentor access is implied.
 */
const LESSON_IDS = new Set(["newton", "algebra", "density"]);
const LEVELS = new Set(["beginner", "intermediate", "advanced"]);

export async function getActiveStudyBuddyContext(client) {
  if (!client?.auth?.getSession || !client?.from) throw new Error("CommonGround client unavailable.");
  const { data, error } = await client.auth.getSession();
  if (error || !data?.session?.user?.id) throw new Error("Sign in to CommonGround before saving learning progress.");
  const userId = data.session.user.id;
  const { data: profile, error: profileError } = await client
    .from("cg_profiles").select("user_id,role,status,consent_accepted_at,consent_version").eq("user_id", userId).maybeSingle();
  if (profileError) throw new Error("Could not verify the CommonGround learner profile.");
  if (!profile || profile.user_id !== userId || profile.status !== "active" ||
      !["participant", "educator", "admin"].includes(profile.role)) {
    throw new Error("An active CommonGround participant profile is required.");
  }
  if (!profile.consent_accepted_at || typeof profile.consent_version !== "string" || !profile.consent_version.trim()) {
    throw new Error("Current CommonGround consent must be recorded before saving learning progress.");
  }
  return { userId, role: profile.role, consentVersion: profile.consent_version };
}

export function buildPrivateProgressRow(record) {
  if (!record || record.status !== "USER_APPROVED_EXPORT") throw new Error("Explicit learner approval is required.");
  const lessonId = record.lesson?.id;
  const level = record.lesson?.level;
  if (!LESSON_IDS.has(lessonId) || !LEVELS.has(level)) throw new Error("Unsupported lesson or explanation level.");
  if (!Array.isArray(record.results) || record.results.length !== 2) throw new Error("A complete two-question session is required.");
  const results = record.results.map((item, index) => {
    const expectedKind = index === 0 ? "diagnostic" : "practice";
    if (item.question_kind !== expectedKind) throw new Error("Question outcomes must follow the diagnostic and practice sequence.");
    if (typeof item.first_attempt_correct !== "boolean" ||
        typeof item.eventually_correct !== "boolean" ||
        !Number.isInteger(item.attempts) || item.attempts < 1 || item.attempts > 100 ||
        typeof item.hint_used !== "boolean" ||
        !["CORRECT_ANSWER", "WORKED_SOLUTION_SHOWN"].includes(item.resolution)) {
      throw new Error("Invalid learner outcome record.");
    }
    if (item.first_attempt_correct && !item.eventually_correct) throw new Error("A correct first attempt must remain eventually correct.");
    if ((item.resolution === "CORRECT_ANSWER") !== item.eventually_correct) throw new Error("Resolution does not match the eventual outcome.");
    return {
      question_kind: item.question_kind,
      first_attempt_correct: item.first_attempt_correct,
      eventually_correct: item.eventually_correct,
      attempts: item.attempts,
      hint_used: item.hint_used,
      resolution: item.resolution
    };
  });
  const firstTry = results.filter(x => x.first_attempt_correct).length;
  const resolved = results.filter(x => x.eventually_correct).length;
  if (record.score_first_attempt !== firstTry || record.eventually_correct !== resolved || record.total !== 2) {
    throw new Error("Progress summary does not match the question outcomes.");
  }
  return {
    lesson_id: lessonId,
    explanation_level: level,
    results,
    first_try_correct: firstTry,
    eventually_correct: resolved,
    question_count: 2
  };
}

export async function saveApprovedProgress(client, record, approved) {
  if (approved !== true) throw new Error("Tick the learner approval control before saving.");
  const context = await getActiveStudyBuddyContext(client);
  const row = buildPrivateProgressRow(record);
  const { data, error } = await client.from("cg_study_buddy_sessions")
    .insert({ user_id: context.userId, consent_version: context.consentVersion, ...row })
    .select("session_id,created_at").single();
  if (error || !data?.session_id) throw new Error("Progress was not saved to CommonGround. " + (error?.message || ""));
  return { sessionId: data.session_id, createdAt: data.created_at };
}
