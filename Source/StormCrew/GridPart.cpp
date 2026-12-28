#include "GridPart.h"

#include "PowerGridSubsystem.h"

static UPowerGridSubsystem* Grid(const AActor* Actor)
{
	const UWorld* World = Actor->GetWorld();
	return World ? World->GetSubsystem<UPowerGridSubsystem>() : nullptr;
}

bool AGridPart::CanUse() const
{
	const UPowerGridSubsystem* G = Grid(this);
	return !bBusy && G && G->NeedsFixing(this);
}

bool AGridPart::CanTest() const
{
	if (bBusy) return false;
	if (Kind == EGridKind::Fuse || Kind == EGridKind::Transformer) return true;
	return Kind == EGridKind::Line && CanUse();
}

bool AGridPart::IsLit() const
{
	const UPowerGridSubsystem* G = Grid(this);
	return G && G->IsLit(this);
}

bool AGridPart::IsLive() const
{
	const UPowerGridSubsystem* G = Grid(this);
	return G && G->IsLive(this);
}

bool AGridPart::TryToFix()
{
	UPowerGridSubsystem* G = Grid(this);
	return G && G->TryToFix(this);
}

void AGridPart::Swing(const FTransform& From, const FTransform& To, float Alpha)
{
	// Slerp turns by the shortest route. Blending the three angles separately would wobble.
	SetActorLocationAndRotation(
		FMath::Lerp(From.GetLocation(), To.GetLocation(), Alpha),
		FQuat::Slerp(From.GetRotation(), To.GetRotation(), Alpha));
}

FText AGridSwitch::GetPrompt() const
{
	const UPowerGridSubsystem* G = Grid(this);
	return G && G->IsClosed(this) ? PromptWhenClosed : Prompt;
}

bool AGridSwitch::SendPower()
{
	UPowerGridSubsystem* G = Grid(this);
	return G && G->SetSwitch(this, true);
}

void AGridSwitch::CutPower()
{
	if (UPowerGridSubsystem* G = Grid(this)) G->SetSwitch(this, false);
}

TArray<AGridPart*> AGridSwitch::WhatComesOn() const
{
	TArray<AGridPart*> On;
	for (AGridPart* Part : PowerOrder)
	{
		if (Part && Part->IsLit()) On.Add(Part);
	}
	return On;
}

void AGridSwitch::FinishedLighting()
{
	const UPowerGridSubsystem* G = Grid(this);
	if (G) G->Say(G->IsEverythingLit() ? SaysWhenAllLit : SaysWhenSomeLit);
}

bool AGridGenerator::IsRunning() const
{
	const UPowerGridSubsystem* G = Grid(this);
	return G && G->HasGenerator(House);
}

void AGridGenerator::Stop()
{
	UPowerGridSubsystem* G = Grid(this);
	if (!G || !IsRunning()) return;
	G->StopGenerator(House);
	G->Say(SaysWhenFixed);
}
