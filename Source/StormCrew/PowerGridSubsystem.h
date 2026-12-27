// Connects the parts placed in the level to the rules in PowerGridRules.h.
// A world subsystem is an object Unreal makes once per level and keeps for as long as it is open.
#pragma once

#include "CoreMinimal.h"
#include "GridPart.h"
#include "PowerGridRules.h"
#include "Subsystems/WorldSubsystem.h"
#include "PowerGridSubsystem.generated.h"

UCLASS()
class STORMCREW_API UPowerGridSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

	bool IsLit(const AGridPart* Part) const;
	bool IsLive(const AGridPart* Part) const;
	bool IsClosed(const AGridPart* Device) const;
	bool NeedsFixing(const AGridPart* Part) const;
	bool HasGenerator(const AGridPart* House) const;

	bool SetSwitch(AGridSwitch* Switch, bool bClosed);
	bool TryToFix(AGridPart* Part);
	void StopGenerator(AGridPart* House);
	bool IsEverythingLit() const;

	/** Put a line of speech on the player's screen. */
	void Say(const FText& Line) const;

private:
	PowerGrid::FRules Rules;

	UPROPERTY()
	TArray<TObjectPtr<AGridPart>> Parts; // Same order as the rules.

	TMap<TWeakObjectPtr<const AGridPart>, int> Numbers;

	int NumberOf(const AGridPart* Part) const;
	int AddPart(AGridPart* Part, int Depth);
	void Show(const PowerGrid::FReport& Report);
	void DarkenWhatLostPower();
	AGridGenerator* GeneratorAt(const AGridPart* House) const;
	class AStormCrewCharacter* Player() const;
};
