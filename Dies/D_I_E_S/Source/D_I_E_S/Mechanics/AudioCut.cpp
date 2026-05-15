// Copyright (c) 2026 DIES Project. All Rights Reserved.

#include "AudioCut.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "AudioDevice.h"

UAudioCut::UAudioCut()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UAudioCut::BeginPlay()
{
	Super::BeginPlay();
}

void UAudioCut::UpdateSpeakingPermission(int32 PlayerIndex)
{
	int32 CurrentIdx = 0;
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		if (APlayerController* PC = It->Get())
		{
			bool bShouldMute = (PlayerIndex != -1 && CurrentIdx != PlayerIndex);
			ApplyMuteState(PC, bShouldMute);
			CurrentIdx++;
		}
	}

	UE_LOG(LogTemp, Warning, TEXT("AudioCut: Speaking Permission updated for Player %d"), PlayerIndex);
}

void UAudioCut::MuteAll()
{
	if (FAudioDeviceHandle AudioDevice = GetWorld()->GetAudioDevice())
	{
		AudioDevice->SetTransientPrimaryVolume(0.0f);
	}
	UE_LOG(LogTemp, Warning, TEXT("AudioCut: All Audio Muted"));
}

void UAudioCut::UnmuteAll()
{
	if (FAudioDeviceHandle AudioDevice = GetWorld()->GetAudioDevice())
	{
		AudioDevice->SetTransientPrimaryVolume(1.0f);
	}
	UE_LOG(LogTemp, Warning, TEXT("AudioCut: All Audio Unmuted"));
}

void UAudioCut::ApplyMuteState(APlayerController* PC, bool bMuted)
{
	if (!PC) return;

	// In a real project with VOIP, we would use:
	// PC->SetAudioListenerOverride(nullptr, FVector::ZeroVector, FRotator::ZeroRotator);
	// or toggle voice chat via OnlineSubsystem.
	
	// For this prototype, we log the state change.
	FString PlayerName = PC->GetPawn() ? PC->GetPawn()->GetName() : TEXT("Unknown Player");
	UE_LOG(LogTemp, Log, TEXT("AudioCut: Player %s Mute State: %s"), *PlayerName, bMuted ? TEXT("MUTED") : TEXT("UNMUTED"));
}
