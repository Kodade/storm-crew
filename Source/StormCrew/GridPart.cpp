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
