// Copyright (c) 2026 DIES Project. All Rights Reserved.

#include "DIESPlayerController.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedInputComponent.h"
#include "InputMappingContext.h"
#include "UObject/ConstructorHelpers.h"
#include "EngineUtils.h"
#include "CineCameraActor.h"
#include "GameFramework/Pawn.h"

ADIESPlayerController::ADIESPlayerController()
{
	bIsFirstPerson = true;

	static ConstructorHelpers::FObjectFinder<UInputMappingContext> MappingContextFinder(TEXT("/Game/Inputs/IMC_DIES"));
	if (MappingContextFinder.Succeeded())
	{
		DefaultMappingContext = MappingContextFinder.Object;
	}
}

void ADIESPlayerController::BeginPlay()
{
	Super::BeginPlay();

	if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Yellow, FString::Printf(TEXT("Controller [%s] BeginPlay"), *GetName()));

	if (IsLocalController())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
		{
			if (IsValid(DefaultMappingContext))
			{
				if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Green, TEXT("Adding Mapping Context (Priority 100)"));
				Subsystem->ClearAllMappings();
				Subsystem->AddMappingContext(DefaultMappingContext, 100);
			}
			else
			{
				if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Red, TEXT("DefaultMappingContext is NULL!"));
			}
		}
	}
}

void ADIESPlayerController::RequestCameraSwitch()
{
	if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.f, FColor::Cyan, TEXT("RequestCameraSwitch Called"));
	AActor* TwoDCamera = nullptr;

	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* Actor = *It;
		FString ActorName = Actor->GetName().ToLower();
		
		// Check internal name, tag, or label (if in editor)
		bool bMatch = ActorName.Contains(TEXT("2dcamera")) || Actor->ActorHasTag(TEXT("2dcamera"));
		
#if WITH_EDITOR
		if (!bMatch)
		{
			bMatch = Actor->GetActorLabel().ToLower().Contains(TEXT("2dcamera"));
		}
#endif

		if (bMatch)
		{
			TwoDCamera = Actor;
			break;
		}
	}

	if (TwoDCamera)
	{
		if (bIsFirstPerson)
		{
			if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.f, FColor::Green, FString::Printf(TEXT("Switching to: %s"), *TwoDCamera->GetName()));
			SetViewTargetWithBlend(TwoDCamera, 0.3f);
			bIsFirstPerson = false;
		}
		else
		{
			if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.f, FColor::Green, TEXT("Switching to 1P"));
			SetViewTargetWithBlend(GetPawn(), 0.3f);
			bIsFirstPerson = true;
		}
	}
	else
	{
		if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Red, TEXT("2D Camera NOT FOUND!"));
		
		int32 CamCount = 0;
		for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It)
		{
			CamCount++;
			if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Orange, FString::Printf(TEXT("Found Cam [%d]: %s"), CamCount, *It->GetName()));
		}
		
		if (CamCount == 0 && GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Red, TEXT("NO CameraActors found in World!"));
	}
}
