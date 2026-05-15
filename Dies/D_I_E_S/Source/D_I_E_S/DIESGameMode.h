// Copyright (c) 2026 DIES Project. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DIESGameMode.generated.h"

UCLASS()
class D_I_E_S_API ADIESGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ADIESGameMode();

	UFUNCTION(BlueprintCallable, Category = "Game")
	void NotifyPlayerDied();

protected:
	void RestartLevel();

	FTimerHandle RestartTimerHandle;
};
