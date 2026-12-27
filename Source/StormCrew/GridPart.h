// Things on the street that carry power, protect a line, or light up.
// The Blueprints in Content/StormCrew/Blueprints are built on these classes. C++ decides what
// happens; Blueprints decide what it looks and sounds like.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GridPart.generated.h"

UENUM(BlueprintType)
enum class EGridKind : uint8
{
	None UMETA(ToolTip = "Not part of the grid."),
	Switch,
	Fuse,
	Line,
	Transformer,
	Load UMETA(ToolTip = "Lights up when it has power: a house or a street light.")
};

UENUM(BlueprintType)
enum class EGridFault : uint8
{
	None,
	Broken UMETA(ToolTip = "A gap in the wire. Everything below it is dark."),
	Shorted UMETA(ToolTip = "Something is touching the line. The nearest fuse or switch above it opens.")
};

UCLASS(Blueprintable)
class STORMCREW_API AGridPart : public AActor
{
	GENERATED_BODY()

public:
	/** What this is. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	EGridKind Kind = EGridKind::None;

	/** The part that feeds this one. Empty means it is connected straight to the substation. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	TObjectPtr<AGridPart> FedBy;

	/** What the storm did to it before the game starts. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	EGridFault StartsWith = EGridFault::None;

	/** Fuses and switches only: starts open, which for a fuse means blown. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	bool bStartsOpen = false;

	/** What the screen says when you look at it and can do something. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player")
	FText Prompt;

	/** How far away you can use it, in centimetres. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player")
	float Reach = 280.f;

	/** What someone says once you have fixed it. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player", meta = (MultiLine = true))
	FText SaysWhenFixed;

	/** What someone says when this is why a fuse or the switch opened. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player", meta = (MultiLine = true))
	FText SaysWhenItTrips;

	/** True while an animation is playing, so it cannot be used twice. */
	UPROPERTY(BlueprintReadWrite, Category = "Player")
	bool bBusy = false;

	/** Is there anything for the player to do here right now? */
	UFUNCTION(BlueprintPure, Category = "Player")
	virtual bool CanUse() const;

	virtual FText GetPrompt() const { return Prompt; }

	UFUNCTION(BlueprintPure, Category = "Grid")
	bool IsLit() const;

	/** Would touching it hurt? */
	UFUNCTION(BlueprintPure, Category = "Grid")
	bool IsLive() const;

	/** Try to fix it. Returns false, and shocks the player, if it is live. */
	UFUNCTION(BlueprintCallable, Category = "Grid")
	bool TryToFix();

	/** Move this from one place to another. Alpha 0 is From and 1 is To. */
	UFUNCTION(BlueprintCallable, Category = "Player")
	void Swing(const FTransform& From, const FTransform& To, float Alpha);

	// Blueprints fill these in.

	/** The player pressed the use key on this. */
	UFUNCTION(BlueprintImplementableEvent, BlueprintCallable, Category = "Player")
	void Use();

	/** Power has reached this and stayed. */
	UFUNCTION(BlueprintImplementableEvent, BlueprintCallable, Category = "Grid")
	void PowerOn();

	UFUNCTION(BlueprintImplementableEvent, BlueprintCallable, Category = "Grid")
	void PowerOff();

	/** Power reached this for a moment before something tripped. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Grid")
	void FlashOnce();

	/** This is where electricity just went somewhere it should not. */
	UFUNCTION(BlueprintImplementableEvent, BlueprintCallable, Category = "Grid")
	void Spark();

	/** This fuse just blew, or this generator just burned out. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Grid")
	void Blow();
};

/** The switch at the head of the street. */
UCLASS(Blueprintable)
class STORMCREW_API AGridSwitch : public AGridPart
{
	GENERATED_BODY()

public:
	AGridSwitch() { Kind = EGridKind::Switch; bStartsOpen = true; }

	/** What comes back on, in order. Drag entries to change the rhythm of the street. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	TArray<TObjectPtr<AGridPart>> PowerOrder;

	/** What the screen says when the switch is closed, so using it would open it. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player")
	FText PromptWhenClosed;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player", meta = (MultiLine = true))
	FText SaysWhenAllLit;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player", meta = (MultiLine = true))
	FText SaysWhenSomeLit;

	virtual bool CanUse() const override { return !bBusy; }
	virtual FText GetPrompt() const override;

	/** Send power down the street. Returns false if it tripped straight back open. */
	UFUNCTION(BlueprintCallable, Category = "Grid")
	bool SendPower();

	UFUNCTION(BlueprintCallable, Category = "Grid")
	void CutPower();

	/** The parts of Power Order that have power now. */
	UFUNCTION(BlueprintPure, Category = "Grid")
	TArray<AGridPart*> WhatComesOn() const;

	/** Call when the last light is on. */
	UFUNCTION(BlueprintCallable, Category = "Grid")
	void FinishedLighting();
};

/** A home generator. It lights its own house and pushes power back up the line. */
UCLASS(Blueprintable)
class STORMCREW_API AGridGenerator : public AGridPart
{
	GENERATED_BODY()

public:
	/** The house it is plugged into. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grid")
	TObjectPtr<AGridPart> House;

	UFUNCTION(BlueprintPure, Category = "Grid")
	bool IsRunning() const;

	virtual bool CanUse() const override { return !bBusy && IsRunning(); }

	UFUNCTION(BlueprintCallable, Category = "Grid")
	void Stop();
};
