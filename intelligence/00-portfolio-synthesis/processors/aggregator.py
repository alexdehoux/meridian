from collections import Counter

_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "are", "not", "has",
    "have", "from", "but", "can", "its", "our", "their", "they", "user",
    "users", "will", "been", "when", "into", "than", "what", "which",
}


def _content_words(text: str) -> set:
    words = text.lower().replace("/", " ").replace("-", " ").split()
    return {w for w in words if len(w) > 4 and w not in _STOPWORDS}


def extract_brief_summary(brief: dict) -> dict:
    themes = brief.get("pain_themes", [])
    gaps = brief.get("roadmap_gaps", [])
    return {
        "session_id": brief.get("session_id", "unknown"),
        "operating_mode": brief.get("operating_mode", "unknown"),
        "theme_count": len(themes),
        "gap_count": len(gaps),
        "themes": themes,
        "gaps": gaps,
    }


def _theme_name(t: dict) -> str:
    return t.get("theme_name") or t.get("theme", "")


def _theme_signal_count(t: dict) -> int:
    sc = t.get("signal_count")
    if sc is not None:
        return sc
    freq = t.get("frequency", "")
    return {"high": 8, "medium": 4, "low": 2}.get(freq, 0)


def cluster_themes(summaries: list[dict]) -> list[dict]:
    all_themes = []
    for s in summaries:
        for t in s["themes"]:
            name = _theme_name(t)
            summary = t.get("summary", "")
            all_themes.append({
                "session_id": s["session_id"],
                "theme_name": name,
                "signal_count": _theme_signal_count(t),
                "words": _content_words(name + " " + summary),
            })

    clusters = []
    assigned = [False] * len(all_themes)

    for i, t_i in enumerate(all_themes):
        if assigned[i]:
            continue
        cluster = [t_i]
        assigned[i] = True
        for j, t_j in enumerate(all_themes):
            if assigned[j] or t_j["session_id"] == t_i["session_id"]:
                continue
            if len(t_i["words"] & t_j["words"]) >= 2:
                cluster.append(t_j)
                assigned[j] = True

        if len(cluster) >= 2:
            total_signals = sum(t.get("signal_count") or 0 for t in cluster)
            clusters.append({
                "theme_cluster": cluster[0]["theme_name"],
                "contributing_themes": [
                    {"session_id": t["session_id"], "theme_name": t["theme_name"], "signal_count": t.get("signal_count")}
                    for t in cluster
                ],
                "signal_count_total": total_signals,
                "appears_in_count": len({t["session_id"] for t in cluster}),
            })

    return clusters


def find_shared_gaps(summaries: list[dict]) -> list[dict]:
    all_gaps = []
    for s in summaries:
        for g in s["gaps"]:
            desc = g.get("description", "")
            all_gaps.append({
                "session_id": s["session_id"],
                "description": desc,
                "words": _content_words(desc),
            })

    shared = []
    used = [False] * len(all_gaps)

    for i, g_i in enumerate(all_gaps):
        if used[i]:
            continue
        group = [g_i]
        used[i] = True
        for j, g_j in enumerate(all_gaps):
            if used[j] or g_j["session_id"] == g_i["session_id"]:
                continue
            if len(g_i["words"] & g_j["words"]) >= 2:
                group.append(g_j)
                used[j] = True

        if len(group) >= 2:
            sessions = list({g["session_id"] for g in group})
            shared.append({
                "gap_summary": group[0]["description"],
                "appears_in": sessions,
                "platform_opportunity": len(sessions) >= 2,
            })

    return shared


def operating_mode_distribution(summaries: list[dict]) -> dict:
    counts = Counter(s["operating_mode"] for s in summaries)
    return dict(counts)


def build_llm_context(summaries: list[dict], portfolio_themes: list[dict], shared_gaps: list[dict]) -> str:
    lines = [f"Portfolio size: {len(summaries)} PM areas\n"]

    lines.append("=== PER-BRIEF SUMMARIES ===")
    for s in summaries:
        lines.append(f"\nBrief: {s['session_id']} (mode: {s['operating_mode']})")
        lines.append(f"  Themes ({s['theme_count']}):")
        for t in s["themes"][:5]:
            name = _theme_name(t)
            summary = t.get("summary", "")
            sig = _theme_signal_count(t)
            val = t.get("validation_status", "n/a")
            lines.append(f"    - {name} [signals={sig}, validation={val}]")
            if summary:
                lines.append(f"      {summary}")
        lines.append(f"  Roadmap gaps ({s['gap_count']}):")
        for g in s["gaps"][:4]:
            gap_id = g.get("gap_id", g.get("gap_index", ""))
            desc = g.get("description", "")
            priority = g.get("priority") or g.get("evidence_strength", "n/a")
            label = f"[{gap_id}] " if gap_id != "" else ""
            lines.append(f"    - {label}{desc} (strength: {priority})")
        intra = s.get("_brief_contradictions", [])
        if intra:
            lines.append(f"  Intra-brief contradictions ({len(intra)}):")
            for c in intra[:2]:
                lines.append(f"    - {c.get('description', c)}")

    if portfolio_themes:
        lines.append("\n=== PORTFOLIO THEMES (cross-PM clusters) ===")
        for pt in portfolio_themes:
            lines.append(f"  - {pt['theme_cluster']}: {pt['appears_in_count']} areas, {pt['signal_count_total']} signals total")
            for ct in pt["contributing_themes"]:
                lines.append(f"      [{ct['session_id']}] {ct['theme_name']}")

    if shared_gaps:
        lines.append("\n=== SHARED ROADMAP GAPS ===")
        for sg in shared_gaps:
            lines.append(f"  - {sg['gap_summary']} → appears in: {', '.join(sg['appears_in'])}")

    return "\n".join(lines)


def build_meridian_context(summaries: list[dict], bundles: dict | None = None) -> str:
    lines = ["=== TEAM PERSPECTIVES ==="]

    for s in summaries:
        session_id = s.get("session_id", "unknown")
        bundle = (bundles or {}).get(session_id, {}) if bundles else {}
        source_team = bundle.get("source_team", session_id) if bundle else session_id

        lines.append(f"\n--- {source_team} ({session_id}) ---")

        # Operating assumptions
        assumptions = bundle.get("organizational_assumptions", []) if bundle else []
        lines.append("Operating assumptions:")
        if assumptions:
            for assumption in assumptions:
                lines.append(f"  * {assumption}")
        else:
            lines.append("  * (none recorded)")

        # Team interpretation
        local_interpretation = bundle.get("local_interpretation", "") if bundle else ""
        lines.append(f"Team interpretation: {local_interpretation or '(none recorded)'}")

        # Confidence signals
        confidence_language = bundle.get("confidence_language", []) if bundle else []
        confidence_str = "; ".join(confidence_language) if confidence_language else "(none recorded)"
        lines.append(f"Confidence signals: {confidence_str}")

        # Emerging observations
        emerging_observations = bundle.get("emerging_observations", []) if bundle else []
        lines.append("Emerging observations:")
        if emerging_observations:
            for obs in emerging_observations:
                lines.append(f"  - {obs}")
        else:
            lines.append("  - (none recorded)")

        # Key findings — up to 4 themes, up to 2 evidence items each
        themes = s.get("themes", [])
        theme_count = s.get("theme_count", len(themes))
        lines.append(f"\nKey findings ({theme_count} themes):")
        for t in themes[:4]:
            theme_text = _theme_name(t)[:120]
            lines.append(f"  - {theme_text}")
            evidence_list = t.get("evidence", [])
            for ev in evidence_list[:2]:
                lines.append(f"      Evidence: {str(ev)[:150]}")

        # Internal evidence tensions — ALL contradictions
        contradictions = s.get("_brief_contradictions", [])
        lines.append(f"\nInternal evidence tensions ({len(contradictions)}):")
        for c in contradictions:
            external_claim = str(c.get("external_claim", ""))[:200]
            internal_claim = str(c.get("internal_claim", ""))[:200]
            implication = str(c.get("implication", ""))[:200]
            severity = c.get("severity", "unknown")
            lines.append(f"  {severity} Data shows: {external_claim}")
            lines.append(f"             Team reads: {internal_claim}")
            lines.append(f"             Consequence: {implication}")

        # Roadmap gaps — up to 3
        gaps = s.get("gaps", [])
        gap_count = s.get("gap_count", len(gaps))
        lines.append(f"\nRoadmap gaps ({gap_count}):")
        for g in gaps[:3]:
            desc = str(g.get("description", ""))[:120]
            lines.append(f"  - {desc}")

    # Section 2: Synthesis directive
    lines.append("\n=== SYNTHESIS DIRECTIVE ===")
    lines.append("Reason across the team perspectives above to identify:")
    lines.append("  1. Organizational hypotheses — what theories of change appear across teams (explicitly or implicitly)")
    lines.append("  2. Reinforcing evidence — what signals make each hypothesis feel validated")
    lines.append("  3. Contradictory evidence — what signals contradict hypotheses, and the structural reason they stay invisible")
    lines.append("  4. Hidden operational drivers — what actually predicts the outcome, crossing team boundaries")
    lines.append("  5. Local optimization patterns — how each team is locally rational while contributing to drift")
    lines.append("  6. Strategic drift — severity, vector, and consequence if uninterrupted")

    return "\n".join(lines)
