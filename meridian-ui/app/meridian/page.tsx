"use client";

import { useState, useEffect } from "react";
import MeridianLayout    from "@/components/meridian/MeridianLayout";
import InputsView        from "@/components/meridian/InputsView";
import SynthesisView     from "@/components/meridian/SynthesisView";
import LeadershipView    from "@/components/meridian/LeadershipView";
import GuardrailsView    from "@/components/meridian/GuardrailsView";
import { DEMO_ARTIFACT, DEMO_TEAMS } from "@/lib/meridian-demo";
import type { MeridianTab, StrategicDriftArtifact, MeridianTeamPerspective } from "@/lib/meridian-types";

export default function MeridianPage() {
  const [activeTab, setActiveTab] = useState<MeridianTab>("leadership");
  const [artifact, setArtifact]   = useState<StrategicDriftArtifact>(DEMO_ARTIFACT);
  const [teams,    setTeams]      = useState<MeridianTeamPerspective[]>(DEMO_TEAMS);

  useEffect(() => {
    fetch("/api/meridian-artifact")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d?.schema_version) setArtifact(d); })
      .catch(() => {});

    fetch("/api/meridian-inputs")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (Array.isArray(d) && d.length) setTeams(d); })
      .catch(() => {});
  }, []);

  const content = () => {
    switch (activeTab) {
      case "inputs":     return <InputsView teams={teams} />;
      case "synthesis":  return <SynthesisView teams={teams} artifact={artifact} />;
      case "leadership": return <LeadershipView artifact={artifact} />;
      case "guardrails": return <GuardrailsView />;
    }
  };

  return (
    <MeridianLayout activeTab={activeTab} onTabChange={setActiveTab}>
      {content()}
    </MeridianLayout>
  );
}
