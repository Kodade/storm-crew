// The player. BP_Lineman is built on this and adds the camera, flashlight and controls.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "StormCrewCharacter.generated.h"

class AGridPart;

UCLASS(Blueprintable)
class STORMCREW_API AStormCrewCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	/** The thing in front of the player that the use key works on. Empty if there is none. */
	UPROPERTY(BlueprintReadOnly, Category = "Player")
	TObjectPtr<AGridPart> LookedAt;

	/** The first thing the dispatcher says. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAtStart;

	/** After a shock with the street switched on. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAfterShock;

	/** After a shock caused by someone's generator. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Words", meta = (MultiLine = true))
	FText SaysAfterGeneratorShock;

	/** Use whatever the player is looking at. */
	UFUNCTION(BlueprintCallable, Category = "Player")
	void UseWhatIsLookedAt();

	/** Played when the player is shocked. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Player")
	TObjectPtr<class USoundBase> ShockSound;

	/** The newest line wins. The one on screen gets a moment to finish, and older ones are dropped. */
	void Say(const FText& Line);

	void Shock(bool bFromGenerator);

	/** Show the prompt for what is looked at. Empty hides it. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Player")
	void ShowPrompt(const FText& Text);

	/** Show a line of speech. Empty hides it. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Player")
	void ShowLine(const FText& Text);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	FText Waiting;
	FText PromptOnScreen;
	FTimerHandle LineTimer;

	AGridPart* FindWhatIsLookedAt() const;
	void NextLine();
};
