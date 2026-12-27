using UnrealBuildTool;

public class StormCrewTarget : TargetRules
{
	public StormCrewTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("StormCrew");
	}
}
