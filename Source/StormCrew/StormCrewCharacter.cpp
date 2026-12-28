#include "StormCrewCharacter.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "PowerGridSubsystem.h"
#include "TimerManager.h"

UPowerGridSubsystem* AStormCrewCharacter::Grid() const
{
	return GetWorld()->GetSubsystem<UPowerGridSubsystem>();
}

void AStormCrewCharacter::BeginPlay()
{
	Super::BeginPlay();
	StartedAt = GetActorLocation();
	FTimerHandle Unused;
	GetWorldTimerManager().SetTimer(Unused, FTimerDelegate::CreateWeakLambda(this, [this] { Say(SaysAtStart); }), 2.f, false);
}

void AStormCrewCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	bHasWalked |= FVector::Dist2D(GetActorLocation(), StartedAt) > 400.f;
	LookedAt = FindWhatIsLookedAt();
	if (Job != ECrewJob::None) KeepWorking(DeltaSeconds);
	else if (LookedAt && LookedAt->CanTest() && LookedAt->CanUse()) SayOnce("FirstProblem", SaysAtFirstProblem);
	ToolUp = FMath::FInterpConstantTo(ToolUp, Job == ECrewJob::None ? 0.f : 1.f, DeltaSeconds, 4.5f);

	const FText Prompt = WhatTheKeysDo();
	if (Prompt.EqualTo(PromptOnScreen)) return;
	PromptOnScreen = Prompt;
	ShowPrompt(Prompt);
}

AGridPart* AStormCrewCharacter::FindWhatIsLookedAt()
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
	if (!Part || Hit.Distance > Part->Reach || !(Part->CanUse() || Part->CanTest())) return nullptr;
	ToolReach = Hit.Distance;
	return Part;
}

bool AStormCrewCharacter::CanHangGroundsOn(const AGridPart* Part) const
{
	return Part && Part->CanGround() && !Grid()->WhereGroundsAre();
}

FText AStormCrewCharacter::WhatTheKeysDo() const
{
	if (!Answer.IsEmpty()) return Answer;
	if (Job != ECrewJob::None) return FText::GetEmpty();
	if (!LookedAt) return bHasWalked ? FText::GetEmpty() : ControlsAtStart;
	TArray<FText> Lines;
	if (LookedAt->CanTest()) Lines.Add(TestPrompt);
	if (CanHangGroundsOn(LookedAt)) Lines.Add(GroundPrompt);
	if (LookedAt->CanUse()) Lines.Add(LookedAt->GetPrompt());
	return FText::Join(FText::FromString(TEXT("\n")), Lines);
}

// Once the tester has answered, any other job can cut in.
bool AStormCrewCharacter::HandsFree()
{
	if (Job == ECrewJob::Testing && bAnswered) EndJob(true);
	return Job == ECrewJob::None;
}

void AStormCrewCharacter::StartUsing()
{
	if (!LookedAt || !LookedAt->CanUse() || !HandsFree()) return;
	if (LookedAt->IsA<AGridGrounds>()) StartJob(ECrewJob::TakingGrounds, ECrewTool::Grounds);
	else if (LookedAt->WorkSeconds > 0.f) StartJob(ECrewJob::Fixing, LookedAt->FixedWith);
	else LookedAt->Use();
}

void AStormCrewCharacter::StopUsing()
{
	if (Job == ECrewJob::Fixing) EndJob(false);
}

void AStormCrewCharacter::Test()
{
	if (LookedAt && LookedAt->CanTest() && HandsFree()) StartJob(ECrewJob::Testing, ECrewTool::Tester);
}

void AStormCrewCharacter::Ground()
{
	if (!LookedAt || !HandsFree()) return;
	if (LookedAt->IsA<AGridGrounds>()) StartJob(ECrewJob::TakingGrounds, ECrewTool::Grounds);
	else if (CanHangGroundsOn(LookedAt)) StartJob(ECrewJob::HangingGrounds, ECrewTool::Grounds);
}

void AStormCrewCharacter::StartJob(ECrewJob NewJob, ECrewTool Tool)
{
	Job = NewJob;
	JobOn = LookedAt;
	JobDone = 0.f;
	bAnswered = false;
	Grid()->WorkStartedOn(JobOn);
	if (const FToolLook* Look = Tools.Find(Tool))
	{
		InUse = *Look;
		TakeOut(Look->InHands, Look->OnStick, Look->OutSound, Job == ECrewJob::Fixing ? Look->WorkSound : nullptr, Look->bThrowsSawdust);
	}
}

void AStormCrewCharacter::PoseTool(USceneComponent* Hand, USceneComponent* Pole, USceneComponent* Tip)
{
	Hand->SetVisibility(ToolUp > 0.f, true);
	if (ToolUp <= 0.f) return;
	constexpr float StickInHands = 72.f; // How far the stick reaches past the hands before the pole starts.
	const float Up = FMath::InterpEaseOut(0.f, 1.f, ToolUp, 2.f);
	const float Time = GetWorld()->GetTimeSeconds();
	FVector At = InUse.HoldAt + FVector(-12, 6, -50) * (1.f - Up);
	if (Job == ECrewJob::Fixing) At += FVector(FMath::Sin(Time * 71), FMath::Sin(Time * 93), FMath::Sin(Time * 113)) * InUse.Shake;
	Pole->SetVisibility(InUse.OnStick != nullptr);
	Tip->SetVisibility(InUse.OnStick != nullptr, true);
	if (!InUse.OnStick)
	{
		Hand->SetRelativeLocationAndRotation(At, InUse.Turned);
		return;
	}
	const FVector ToTarget = FVector(ToolReach, 0, 0) - At;
	const float TipLength = InUse.OnStick->GetBoundingBox().Max.X * Tip->GetRelativeScale3D().X;
	const float Length = FMath::Max(5.f, (ToTarget.Size() - StickInHands - TipLength) * Up);
	Hand->SetRelativeLocationAndRotation(At, ToTarget.Rotation());
	Pole->SetRelativeLocation(FVector(StickInHands, 0, 0));
	Pole->SetRelativeScale3D(FVector(Length / 100.f, 1, 1));
	Tip->SetRelativeLocation(FVector(StickInHands + Length, 0, 0));
}

void AStormCrewCharacter::KeepWorking(float DeltaSeconds)
{
	if (LookedAt != JobOn)
	{
		EndJob(false); // Looked away.
		return;
	}
	const float Seconds = Job == ECrewJob::Fixing ? JobOn->WorkSeconds
		: Job == ECrewJob::Testing ? TestSeconds + AnswerSeconds
		: GroundSeconds;
	JobDone = FMath::Min(1.f, JobDone + DeltaSeconds / FMath::Max(Seconds, 0.01f));

	if (Job == ECrewJob::Testing)
	{
		if (!bAnswered && JobDone * Seconds >= TestSeconds) GiveAnswer();
	}
	else if (ToolUp >= 1.f && Job != ECrewJob::TakingGrounds && JobOn->IsLive())
	{
		// The tool has touched it. This also catches a line that comes alive halfway through.
		AGridPart* Part = JobOn;
		const bool bFixing = Job == ECrewJob::Fixing;
		EndJob(false);
		if (bFixing) Part->TryToFix();
		else Grid()->HangGrounds(Part);
		return;
	}
	if (JobDone < 1.f) return;

	AGridPart* Part = JobOn;
	const ECrewJob Finished = Job;
	EndJob(true);
	if (Finished == ECrewJob::Fixing)
	{
		Part->Use();
		if (Grid()->WhereGroundsAre()) SayOnce("GroundedFix", SaysAtFirstGroundedFix);
	}
	else if (Finished == ECrewJob::HangingGrounds) Grid()->HangGrounds(Part);
	else if (Finished == ECrewJob::TakingGrounds) Grid()->TakeGrounds();
}

void AStormCrewCharacter::EndJob(bool bFinished)
{
	Job = ECrewJob::None;
	JobOn = nullptr;
	JobDone = 0.f;
	Answer = FText::GetEmpty();
	PutAway(bFinished);
}

void AStormCrewCharacter::GiveAnswer()
{
	bAnswered = true;
	const bool bLive = JobOn->IsLive();
	Answer = bLive ? TestedLive : TestedDead;
	TesterSays(bLive);
	if (!bLive) SayOnce("FirstDead", SaysAtFirstDead);
	else if (Grid()->IsLiveFromGenerator(JobOn)) Say(SaysWhenLiveFromGenerator);
	else Say(SaysWhenLive);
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

void AStormCrewCharacter::SayOnce(FName Which, const FText& Line)
{
	if (AlreadySaid.Contains(Which)) return;
	AlreadySaid.Add(Which);
	Say(Line);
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
