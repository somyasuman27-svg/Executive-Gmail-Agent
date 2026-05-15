// Copyright (c) 2026 DIES Project. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AudioCut.generated.h"

UCLASS(ClassGroup=(Custom), meta=(BlueprintSpawnableComponent))
class D_I_E_S_API UAudioCut : public UActorComponent
{
	GENERATED_BODY()

public:	
	UAudioCut();

	/** 
	 * Sets which player is allowed to speak. 
	 * @param PlayerIndex 0 for Player 1, 1 for Player 2, -1 for Mute All 
	 */
	UFUNCTION(BlueprintCallable, Category = "Mechanics")
	void UpdateSpeakingPermission(int32 PlayerIndex);

	UFUNCTION(BlueprintCallable, Category = "Mechanics")
	void MuteAll();

	UFUNCTION(BlueprintCallable, Category = "Mechanics")
	void UnmuteAll();

protected:
	virtual void BeginPlay() override;

private:
	void ApplyMuteState(APlayerController* PC, bool bMuted);
};
