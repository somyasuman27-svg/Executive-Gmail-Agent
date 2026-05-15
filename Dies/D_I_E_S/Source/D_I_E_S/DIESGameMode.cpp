// Copyright (c) 2026 DIES Project. All Rights Reserved.

#include "DIESGameMode.h"
#include "DIESCharacter.h"
#include "DIESPlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "Engine/World.h"

ADIESGameMode::ADIESGameMode()
{
	DefaultPawnClass = ADIESCharacter::StaticClass();
	PlayerControllerClass = ADIESPlayerController::StaticClass();
}

void ADIESGameMode::NotifyPlayerDied()
{
	// Loop all players and call PlayerDied
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		if (APlayerController* PC = It->Get())
		{
			if (ADIESCharacter* Character = Cast<ADIESCharacter>(PC->GetPawn()))
			{
				Character->PlayerDied();
			}
		}
	}

	// Restart level after 3 seconds
	GetWorldTimerManager().SetTimer(RestartTimerHandle, this, &ADIESGameMode::RestartLevel, 3.0f, false);
}

void ADIESGameMode::RestartLevel()
{
	FString MapName = GetWorld()->GetMapName();
	MapName.RemoveFromStart(GetWorld()->StreamingLevelsPrefix);
	
	GetWorld()->ServerTravel(MapName);
}
