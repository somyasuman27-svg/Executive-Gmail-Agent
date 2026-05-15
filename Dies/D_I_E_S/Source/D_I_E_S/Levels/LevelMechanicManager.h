// Copyright (c) 2026 DIES Project. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelMechanicManager.generated.h"

UCLASS()
class D_I_E_S_API ALevelMechanicManager : public AActor
{
	GENERATED_BODY()
	
public:	
	ALevelMechanicManager();

	/** Level 2 Mechanics */
	UFUNCTION(BlueprintCallable, Category = "Level Mechanics")
	void StartLevel2AudioMechanic();

	UFUNCTION(BlueprintCallable, Category = "Level Mechanics")
	void StopLevel2AudioMechanic();

protected:
	virtual void BeginPlay() override;

private:
	FTimerHandle AudioFlipTimerHandle;
};
