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
		if (AGridGrounds* G = Cast<AGridGrounds>(*It)) Grounds = G;
	}
	PutGroundsAway();
	// Wait a tick, so every part has finished its own Begin Play before generators light their houses.
	World.GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(this, [this, &World]
	{
		for (TActorIterator<AGridGenerator> It(&World); It; ++It)
		{
			if (It->StartsAfterWorkOn) StartingLater.Add(*It);
			else StartGenerator(*It);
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
	switch (Rules.Repair(N))
	{
	case PowerGrid::ERepair::Fixed:
		Say(Part->SaysWhenFixed);
		return true;
	case PowerGrid::ERepair::Shocked:
		Shock(Part);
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

void UPowerGridSubsystem::StartGenerator(AGridGenerator* Generator)
{
	const int House = NumberOf(Generator->House);
	if (House == INDEX_NONE || Rules.IsLit(House)) return; // Nobody starts one with the lights on.
	const PowerGrid::FReport Report = Rules.SetGenerator(House, true);
	if (Report.StalledGenerators.empty())
	{
		Generator->PowerOn();
		Generator->House->PowerOn();
		Say(Generator->SaysWhenItStarts);
	}
	else
	{
		Generator->Stall();
		Generator->House->FlashOnce();
		Say(Generator->SaysWhenItStalls);
	}
}

void UPowerGridSubsystem::WorkStartedOn(const AGridPart* Part)
{
	for (int I = StartingLater.Num() - 1; I >= 0; --I)
	{
		AGridGenerator* Generator = StartingLater[I];
		if (Generator->StartsAfterWorkOn != Part) continue;
		StartingLater.RemoveAt(I);
		FTimerHandle Unused;
		GetWorld()->GetTimerManager().SetTimer(Unused, FTimerDelegate::CreateWeakLambda(this, [this, Generator] { StartGenerator(Generator); }), Generator->StartsAfterSeconds, false);
	}
}

bool UPowerGridSubsystem::HangGrounds(AGridPart* Part)
{
	const int N = NumberOf(Part);
	if (N == INDEX_NONE || !Grounds || Grounds->On) return false;
	if (!Rules.Ground(N))
	{
		Shock(Part);
		return false;
	}
	Grounds->On = Part;
	Grounds->SetActorLocation(Part->GroundsGoAt);
	Grounds->Hang(Part->GroundsLook);
	return true;
}

void UPowerGridSubsystem::TakeGrounds()
{
	if (!Grounds || !Grounds->On) return;
	Rules.Unground(NumberOf(Grounds->On));
	Grounds->On = nullptr;
	Grounds->ComeDown();
	PutGroundsAway();
}

// Under the street, where the player cannot look at them.
void UPowerGridSubsystem::PutGroundsAway()
{
	if (Grounds) Grounds->SetActorLocation(FVector(0, 0, -5000));
}

AGridPart* UPowerGridSubsystem::WhereGroundsAre() const
{
	return Grounds ? Grounds->On : nullptr;
}

bool UPowerGridSubsystem::IsLiveFromGenerator(const AGridPart* Part) const
{
	const int N = NumberOf(Part);
	return N != INDEX_NONE && (Rules.IsBackfed(N) || Rules.IsBackfed(Rules[N].FedBy));
}

void UPowerGridSubsystem::Shock(AGridPart* Part)
{
	Part->Spark();
	if (AStormCrewCharacter* P = Player()) P->Shock(IsLiveFromGenerator(Part));
}

void UPowerGridSubsystem::Show(const PowerGrid::FReport& Report)
{
	for (const int Load : Report.Flashed) Parts[Load]->FlashOnce();
	for (const PowerGrid::FReport::FOpened& Opened : Report.Opened)
	{
		Parts[Opened.Device]->Blow();
		Parts[Opened.Cause]->Spark();
		Say(Rules[Opened.Cause].bGrounded && Grounds ? Grounds->SaysWhenItTrips : Parts[Opened.Cause]->SaysWhenItTrips);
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
