using UnrealBuildTool;

public class StormCrewEditorTarget : TargetRules
{
	public StormCrewEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("StormCrew");
	}
}
