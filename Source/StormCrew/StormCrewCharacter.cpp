#include "StormCrewCharacter.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GridPart.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

void AStormCrewCharacter::BeginPlay()
{
	Super::BeginPlay();
	FTimerHandle Unused;
	GetWorldTimerManager().SetTimer(Unused, FTimerDelegate::CreateWeakLambda(this, [this] { Say(SaysAtStart); }), 2.f, false);
}

void AStormCrewCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	LookedAt = FindWhatIsLookedAt();
	const FText Prompt = LookedAt ? LookedAt->GetPrompt() : FText::GetEmpty();
	if (Prompt.EqualTo(PromptOnScreen)) return;
	PromptOnScreen = Prompt;
	ShowPrompt(Prompt);
}

AGridPart* AStormCrewCharacter::FindWhatIsLookedAt() const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC) return nullptr;
	FVector Eye;
	FRotator Direction;
	PC->GetPlayerViewPoint(Eye, Direction);
	FCollisionQueryParams Query;
	Query.AddIgnoredActor(this);
	FHitResult Hit;
	// The farthest thing you can use is a fuse, from the road with a long stick.
	if (!GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + Direction.Vector() * 1500.f, ECC_Visibility, Query)) return nullptr;
	AGridPart* Part = Cast<AGridPart>(Hit.GetActor());
	return Part && Hit.Distance <= Part->Reach && Part->CanUse() ? Part : nullptr;
}

void AStormCrewCharacter::UseWhatIsLookedAt()
{
	if (LookedAt && LookedAt->CanUse()) LookedAt->Use();
}

void AStormCrewCharacter::Shock(bool bFromGenerator)
{
	LaunchCharacter(GetActorForwardVector() * -420.f + FVector(0, 0, 160), true, true);
	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 3.f, FLinearColor::Black);
	}
	UGameplayStatics::PlaySound2D(this, ShockSound);
	Say(bFromGenerator ? SaysAfterGeneratorShock : SaysAfterShock);
}

void AStormCrewCharacter::Say(const FText& Line)
{
	if (Line.IsEmpty()) return;
	Waiting = Line;
	FTimerManager& Timers = GetWorldTimerManager();
	if (!Timers.IsTimerActive(LineTimer)) NextLine();
	else if (Timers.GetTimerRemaining(LineTimer) > 1.f) Timers.SetTimer(LineTimer, this, &AStormCrewCharacter::NextLine, 1.f, false);
}

void AStormCrewCharacter::NextLine()
{
	const FText Line = Waiting;
	Waiting = FText::GetEmpty();
	ShowLine(Line);
	if (Line.IsEmpty()) return;
	const float ReadingTime = FMath::Max(3.5f, Line.ToString().Len() * 0.065f);
	GetWorldTimerManager().SetTimer(LineTimer, this, &AStormCrewCharacter::NextLine, ReadingTime, false);
}
