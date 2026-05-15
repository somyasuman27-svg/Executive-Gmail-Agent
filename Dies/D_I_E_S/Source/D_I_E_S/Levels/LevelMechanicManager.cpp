// Copyright (c) 2026 DIES Project. All Rights Reserved.

#include "LevelMechanicManager.h"
#include "TimerManager.h"

ALevelMechanicManager::ALevelMechanicManager()
{
	PrimaryActorTick.bCanEverTick = false;
}

void ALevelMechanicManager::BeginPlay()
{
	Super::BeginPlay();
}

void ALevelMechanicManager::StartLevel2AudioMechanic()
{
	// Audio Cut mechanic removed for now
}

void ALevelMechanicManager::StopLevel2AudioMechanic()
{
	GetWorldTimerManager().ClearTimer(AudioFlipTimerHandle);
}
