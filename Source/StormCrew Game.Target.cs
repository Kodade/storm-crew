using UnrealBuildTool;

public class StormCrew GameTarget : TargetRules
{
	public StormCrew GameTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("StormCrew");
	}
}
