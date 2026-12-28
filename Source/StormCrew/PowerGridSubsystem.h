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

	/** Clamp the grounds on. Returns false, and shocks the player, if it is live. */
	bool HangGrounds(AGridPart* Part);
	void TakeGrounds();
	/** The part the grounds are on, or nothing if the player is carrying them. */
	AGridPart* WhereGroundsAre() const;

	/** The player has started doing something here. This can wake a neighbor with a generator. */
	void WorkStartedOn(const AGridPart* Part);

	/** Is it live because of a generator, and not the switch? */
	bool IsLiveFromGenerator(const AGridPart* Part) const;
	bool IsEverythingLit() const;

	/** Put a line of speech on the player's screen. */
	void Say(const FText& Line) const;

private:
	PowerGrid::FRules Rules;

	UPROPERTY()
	TArray<TObjectPtr<AGridPart>> Parts; // Same order as the rules.

	TMap<TWeakObjectPtr<const AGridPart>, int> Numbers;

	UPROPERTY()
	TObjectPtr<AGridGrounds> Grounds;

	UPROPERTY()
	TArray<TObjectPtr<AGridGenerator>> StartingLater;

	int NumberOf(const AGridPart* Part) const;
	int AddPart(AGridPart* Part, int Depth);
	void Show(const PowerGrid::FReport& Report);
	void DarkenWhatLostPower();
	void PutGroundsAway();
	void StartGenerator(AGridGenerator* Generator);
	void Shock(AGridPart* Part);
	AGridGenerator* GeneratorAt(const AGridPart* House) const;
	class AStormCrewCharacter* Player() const;
};
