// The player. BP_Lineman is built on this and adds the camera, flashlight, controls and tools.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GridPart.h"
#include "StormCrewCharacter.generated.h"

/** What one tool looks and sounds like in the player's hands. */
USTRUCT(BlueprintType)
struct FToolLook
{
	GENERATED_BODY()

	/** Gloves and whatever they hold. Stays the same size. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	TObjectPtr<class UStaticMesh> InHands;

	/** What goes on the far end of the long stick. Empty means this tool has no stick. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	TObjectPtr<UStaticMesh> OnStick;

	/** Played when it comes out. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	TObjectPtr<class USoundBase> OutSound;

	/** Loops while the player is working with it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	TObjectPtr<USoundBase> WorkSound;

	/** Where it sits, in centimetres from the eye: forward, right, up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	FVector HoldAt = FVector(40, 14, -24);

	/** How it is turned. The long stick ignores this and points at what you look at. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	FRotator Turned = FRotator::ZeroRotator;

	/** How hard it shakes while working, in centimetres. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	float Shake = 0.1f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tool")
	bool bThrowsSawdust = false;
};

UENUM(BlueprintType)
enum class ECrewJob : uint8
{
	None,
	Fixing,
	Testing,
	HangingGrounds,
	TakingGrounds
};

UCLASS(Blueprintable)
class STORMCREW_API AStormCrewCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	/** The thing in front of the player that a key works on. Empty if there is none. */
	UPROPERTY(BlueprintReadOnly, Category = "Player")
	TObjectPtr<AGridPart> LookedAt;

	/** What the player is doing right now, and to what. */
	UPROPERTY(BlueprintReadOnly, Category = "Player")
	ECrewJob Job = ECrewJob::None;

	UPROPERTY(BlueprintReadOnly, Category = "Player")
	TObjectPtr<AGridPart> JobOn;

	/** How far through the job, from 0 to 1. */
	UPROPERTY(BlueprintReadOnly, Category = "Player")
	float JobDone = 0.f;

	/** 0 with the tool out of sight and 1 with it up and ready. */
	UPROPERTY(BlueprintReadOnly, Category = "Tools")
	float ToolUp = 0.f;

	/** How far the long stick has to reach, in centimetres. */
	UPROPERTY(BlueprintReadOnly, Category = "Tools")
	float ToolReach = 300.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tools")
	TMap<ECrewTool, FToolLook> Tools;

	/** Seconds from lifting the tester to knowing. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tools")
	float TestSeconds = 0.9f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tools")
	float GroundSeconds = 1.3f;

	/** Seconds the tester's answer stays on the screen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tools")
	float AnswerSeconds = 1.8f;

	/** Shown at the start, until the player has walked a little. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText ControlsAtStart;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words")
	FText TestPrompt;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words")
	FText GroundPrompt;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words")
	FText TestedLive;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words")
	FText TestedDead;

	/** The first thing the dispatcher says. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAtStart;

	/** The first time the player gets close to something broken. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAtFirstProblem;

	/** The first time a line tests dead. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAtFirstDead;

	/** The first time something is fixed with the grounds still on. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAtFirstGroundedFix;

	/** A line tests live with the street switched on. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysWhenLive;

	/** A line tests live because of someone's generator. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysWhenLiveFromGenerator;

	/** After a shock with the street switched on. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAfterShock;

	/** After a shock caused by someone's generator. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAfterGeneratorShock;

	/** Played when the player is shocked. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player")
	TObjectPtr<USoundBase> ShockSound;

	// The keys.

	/** Use key down. Some things happen at once and some need it held. */
	UFUNCTION(BlueprintCallable, Category = "Player")
	void StartUsing();

	/** Use key up. Letting go early leaves the job undone. */
	UFUNCTION(BlueprintCallable, Category = "Player")
	void StopUsing();

	UFUNCTION(BlueprintCallable, Category = "Player")
	void Test();

	/** Clamp the grounds on, or take them back. */
	UFUNCTION(BlueprintCallable, Category = "Player")
	void Ground();

	/** Is there a job on that takes time? */
	UFUNCTION(BlueprintPure, Category = "Player")
	bool ShowsProgress() const { return Job != ECrewJob::None && Job != ECrewJob::Testing; }

	/** Move the tool to where it belongs this frame. Hand holds the tool. Pole is a stick one metre
	 *  long, which this stretches until Tip, on the end of it, reaches what the player looks at. */
	UFUNCTION(BlueprintCallable, Category = "Tools")
	void PoseTool(USceneComponent* Hand, USceneComponent* Pole, USceneComponent* Tip);

	/** The newest line wins. The one on screen gets a moment to finish, and older ones are dropped. */
	void Say(const FText& Line);

	void Shock(bool bFromGenerator);

	// Blueprints fill these in.

	/** Show what the keys do here. Empty hides it. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Player")
	void ShowPrompt(const FText& Text);

	/** Show a line of speech. Empty hides it. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Player")
	void ShowLine(const FText& Text);

	/** Bring a tool into view. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Tools")
	void TakeOut(UStaticMesh* InHands, UStaticMesh* OnStick, USoundBase* OutSound, USoundBase* WorkSound, bool bSawdust);

	/** The job is over, finished or not. The tool drops out of view by itself. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Tools")
	void PutAway(bool bFinished);

	UFUNCTION(BlueprintImplementableEvent, Category = "Tools")
	void TesterSays(bool bLive);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	FText Waiting;
	FText PromptOnScreen;
	FText Answer;
	FTimerHandle LineTimer;
	FVector StartedAt = FVector::ZeroVector;
	bool bHasWalked = false;
	bool bAnswered = false;
	TSet<FName> AlreadySaid;
	FToolLook InUse;

	class UPowerGridSubsystem* Grid() const;
	AGridPart* FindWhatIsLookedAt();
	FText WhatTheKeysDo() const;
	bool CanHangGroundsOn(const AGridPart* Part) const;
	bool HandsFree();
	void StartJob(ECrewJob NewJob, ECrewTool Tool);
	void KeepWorking(float DeltaSeconds);
	void EndJob(bool bFinished);
	void GiveAnswer();
	void SayOnce(FName Which, const FText& Line);
	void NextLine();
};
