#include "PowerGridSubsystem.h"

#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "StormCrewCharacter.h"

DEFINE_LOG_CATEGORY_STATIC(LogPowerGrid, Log, All);

namespace
{
	PowerGrid::EKind ToRules(EGridKind Kind)
	{
		switch (Kind)
		{
		case EGridKind::Switch: return PowerGrid::EKind::Switch;
		case EGridKind::Fuse: return PowerGrid::EKind::Fuse;
		case EGridKind::Transformer: return PowerGrid::EKind::Transformer;
		case EGridKind::Load: return PowerGrid::EKind::Load;
		default: return PowerGrid::EKind::Line;
		}
	}

	PowerGrid::EFault ToRules(EGridFault Fault)
	{
		switch (Fault)
		{
		case EGridFault::Broken: return PowerGrid::EFault::Broken;
		case EGridFault::Shorted: return PowerGrid::EFault::Shorted;
		default: return PowerGrid::EFault::None;
		}
	}
}

void UPowerGridSubsystem::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<AGridPart> It(&World); It; ++It)
	{
		if (It->Kind != EGridKind::None) AddPart(*It, 0);
	}
	// Wait a tick, so every part has finished its own Begin Play before generators light their houses.
	World.GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(this, [this, &World]
	{
		for (TActorIterator<AGridGenerator> It(&World); It; ++It)
		{
			const int House = NumberOf(It->House);
			if (House == INDEX_NONE) continue;
			Rules.SetGenerator(House, true);
			It->PowerOn();
			It->House->PowerOn();
		}
	}));
}

// Feeders go in first, because that is the order the rules expect.
int UPowerGridSubsystem::AddPart(AGridPart* Part, int Depth)
{
	if (const int* Known = Numbers.Find(Part)) return *Known;
	if (Depth > 64)
	{
		UE_LOG(LogPowerGrid, Error, TEXT("%s is fed by itself, through other parts. Check Fed By."), *Part->GetActorNameOrLabel());
		return PowerGrid::Substation;
	}
	const int FedBy = Part->FedBy ? AddPart(Part->FedBy, Depth + 1) : PowerGrid::Substation;
	const int Number = Rules.Add(ToRules(Part->Kind), FedBy);
	Rules[Number].Fault = ToRules(Part->StartsWith);
	Rules[Number].bClosed = !Part->bStartsOpen;
	Parts.Add(Part);
	Numbers.Add(Part, Number);
	return Number;
}

int UPowerGridSubsystem::NumberOf(const AGridPart* Part) const
{
	const int* Number = Numbers.Find(Part);
	return Number ? *Number : INDEX_NONE;
}

bool UPowerGridSubsystem::IsLit(const AGridPart* Part) const
{
	const int N = NumberOf(Part);
	return N != INDEX_NONE && Rules.IsLit(N);
}

bool UPowerGridSubsystem::IsLive(const AGridPart* Part) const
{
	const int N = NumberOf(Part);
	return N != INDEX_NONE && Rules.IsLive(N);
}

bool UPowerGridSubsystem::IsClosed(const AGridPart* Device) const
{
	const int N = NumberOf(Device);
	return N != INDEX_NONE && Rules[N].bClosed;
}

bool UPowerGridSubsystem::NeedsFixing(const AGridPart* Part) const
{
	const int N = NumberOf(Part);
	if (N == INDEX_NONE) return false;
	const PowerGrid::FPart& P = Rules[N];
	return P.Fault != PowerGrid::EFault::None || (P.Kind == PowerGrid::EKind::Fuse && !P.bClosed);
}

bool UPowerGridSubsystem::HasGenerator(const AGridPart* House) const
{
	const int N = NumberOf(House);
	return N != INDEX_NONE && Rules[N].bGenerator;
}

bool UPowerGridSubsystem::SetSwitch(AGridSwitch* Switch, bool bClosed)
{
	const int N = NumberOf(Switch);
	if (N == INDEX_NONE) return false;
	Show(Rules.SetSwitch(N, bClosed));
	DarkenWhatLostPower();
	return Rules[N].bClosed;
}

bool UPowerGridSubsystem::TryToFix(AGridPart* Part)
{
	const int N = NumberOf(Part);
	if (N == INDEX_NONE) return false;
	const bool bFromGenerator = Rules.IsBackfed(N) || Rules.IsBackfed(Rules[N].FedBy);
	switch (Rules.Repair(N))
	{
	case PowerGrid::ERepair::Fixed:
		Say(Part->SaysWhenFixed);
		return true;
	case PowerGrid::ERepair::Shocked:
		Part->Spark();
		if (AStormCrewCharacter* P = Player()) P->Shock(bFromGenerator);
		return false;
	default:
		return false;
	}
}

void UPowerGridSubsystem::StopGenerator(AGridPart* House)
{
	const int N = NumberOf(House);
	if (N == INDEX_NONE) return;
	Show(Rules.SetGenerator(N, false));
	DarkenWhatLostPower();
}

void UPowerGridSubsystem::Show(const PowerGrid::FReport& Report)
{
	for (const int Load : Report.Flashed) Parts[Load]->FlashOnce();
	for (const PowerGrid::FReport::FOpened& Opened : Report.Opened)
	{
		Parts[Opened.Device]->Blow();
		Parts[Opened.Cause]->Spark();
		Say(Parts[Opened.Cause]->SaysWhenItTrips);
	}
	for (const int House : Report.RuinedGenerators)
	{
		if (AGridGenerator* Generator = GeneratorAt(Parts[House]))
		{
			Generator->Blow();
			Say(Generator->SaysWhenItTrips);
		}
	}
}

void UPowerGridSubsystem::DarkenWhatLostPower()
{
	for (int N = 0; N < Rules.Num(); ++N)
	{
		if (Rules[N].Kind == PowerGrid::EKind::Load && !Rules.IsLit(N)) Parts[N]->PowerOff();
	}
}

bool UPowerGridSubsystem::IsEverythingLit() const
{
	for (int N = 0; N < Rules.Num(); ++N)
	{
		if (Rules[N].Kind == PowerGrid::EKind::Load && !Rules.HasPower(N)) return false;
	}
	return true;
}

AGridGenerator* UPowerGridSubsystem::GeneratorAt(const AGridPart* House) const
{
	for (TActorIterator<AGridGenerator> It(GetWorld()); It; ++It)
	{
		if (It->House == House) return *It;
	}
	return nullptr;
}

AStormCrewCharacter* UPowerGridSubsystem::Player() const
{
	const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
	return Controller ? Cast<AStormCrewCharacter>(Controller->GetPawn()) : nullptr;
}

void UPowerGridSubsystem::Say(const FText& Line) const
{
	if (AStormCrewCharacter* P = Player()) P->Say(Line);
}
