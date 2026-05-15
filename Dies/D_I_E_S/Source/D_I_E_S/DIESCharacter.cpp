// Copyright (c) 2026 DIES Project. All Rights Reserved.

#include "DIESCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "UObject/ConstructorHelpers.h"
#include "DIESGameMode.h"
#include "DIESPlayerController.h"

ADIESCharacter::ADIESCharacter()
{
	PrimaryActorTick.bCanEverTick = false;

	// Bools
	bMovementInverted = false;
	bMovementSwapped = false;
	bIsDead = false;

	// Capsule Settings
	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.0f);

	// Character Movement Settings
	GetCharacterMovement()->JumpZVelocity = 700.f;
	GetCharacterMovement()->AirControl = 0.35f;
	GetCharacterMovement()->MaxWalkSpeed = 500.f;
	GetCharacterMovement()->GravityScale = 1.5f;
	GetCharacterMovement()->bOrientRotationToMovement = true;

	// Mesh Setup
	static ConstructorHelpers::FObjectFinder<USkeletalMesh> MeshAsset(TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny"));
	if (MeshAsset.Succeeded())
	{
		GetMesh()->SetSkeletalMesh(MeshAsset.Object);
		GetMesh()->SetRelativeLocation(FVector(0.f, 0.f, -90.f));
		GetMesh()->SetRelativeRotation(FRotator(0.f, -90.f, 0.f));
	}

	static ConstructorHelpers::FClassFinder<UAnimInstance> AnimAsset(TEXT("/Game/Characters/Mannequins/Animations/ABP_Manny"));
	if (AnimAsset.Succeeded())
	{
		GetMesh()->SetAnimInstanceClass(AnimAsset.Class);
	}

	// First Person Camera
	FirstPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
	FirstPersonCamera->SetupAttachment(GetCapsuleComponent());
	FirstPersonCamera->SetRelativeLocation(FVector(0.f, 0.f, 70.f));
	FirstPersonCamera->bUsePawnControlRotation = true;
	FirstPersonCamera->SetActive(true);

	// Load Input Actions
	static ConstructorHelpers::FObjectFinder<UInputAction> MoveForwardFinder(TEXT("/Game/Inputs/IA_MoveForward"));
	if (MoveForwardFinder.Succeeded()) MoveForwardAction = MoveForwardFinder.Object;

	static ConstructorHelpers::FObjectFinder<UInputAction> MoveBackwardFinder(TEXT("/Game/Inputs/IA_MoveBackword"));
	if (MoveBackwardFinder.Succeeded()) MoveBackwardAction = MoveBackwardFinder.Object;

	static ConstructorHelpers::FObjectFinder<UInputAction> MoveLeftFinder(TEXT("/Game/Inputs/IA_MoveLeft"));
	if (MoveLeftFinder.Succeeded()) MoveLeftAction = MoveLeftFinder.Object;

	static ConstructorHelpers::FObjectFinder<UInputAction> MoveRightFinder(TEXT("/Game/Inputs/IA_MoveRight"));
	if (MoveRightFinder.Succeeded()) MoveRightAction = MoveRightFinder.Object;

	static ConstructorHelpers::FObjectFinder<UInputAction> JumpFinder(TEXT("/Game/Inputs/IA_Jump"));
	if (JumpFinder.Succeeded()) JumpAction = JumpFinder.Object;

	static ConstructorHelpers::FObjectFinder<UInputAction> SwitchCameraFinder(TEXT("/Game/Inputs/IA_SwitchCamera"));
	if (SwitchCameraFinder.Succeeded()) SwitchCameraAction = SwitchCameraFinder.Object;
}

void ADIESCharacter::BeginPlay()
{
	Super::BeginPlay();
	if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Yellow, FString::Printf(TEXT("Character [%s] BeginPlay"), *GetName()));
}

void ADIESCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 5.f, FColor::Orange, FString::Printf(TEXT("Character [%s] SetupInput"), *GetName()));

	if (TObjectPtr<UEnhancedInputComponent> EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		if (IsValid(MoveForwardAction)) EnhancedInputComponent->BindAction(MoveForwardAction, ETriggerEvent::Triggered, this, &ADIESCharacter::MoveForward);
		if (IsValid(MoveBackwardAction)) EnhancedInputComponent->BindAction(MoveBackwardAction, ETriggerEvent::Triggered, this, &ADIESCharacter::MoveBackward);
		if (IsValid(MoveLeftAction)) EnhancedInputComponent->BindAction(MoveLeftAction, ETriggerEvent::Triggered, this, &ADIESCharacter::MoveLeft);
		if (IsValid(MoveRightAction)) EnhancedInputComponent->BindAction(MoveRightAction, ETriggerEvent::Triggered, this, &ADIESCharacter::MoveRight);

		if (IsValid(JumpAction))
		{
			EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &ADIESCharacter::HandleJump);
			EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
		}

		if (IsValid(SwitchCameraAction))
		{
			EnhancedInputComponent->BindAction(SwitchCameraAction, ETriggerEvent::Started, this, &ADIESCharacter::HandleSwitchCamera);
		}
	}
}

void ADIESCharacter::HandleJump()
{
	if (bIsDead) return;

	bool bCanJump = CanJump();
	FString ModeStr = UEnum::GetValueAsString(GetCharacterMovement()->MovementMode);

	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(-1, 2.f, bCanJump ? FColor::Blue : FColor::Red, 
			FString::Printf(TEXT("JUMP: CanJump=%s, Mode=%s, VelZ=%.2f"), 
			bCanJump ? TEXT("TRUE") : TEXT("FALSE"), *ModeStr, GetVelocity().Z));
	}

	Jump();
}

void ADIESCharacter::HandleSwitchCamera()
{
	if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.f, FColor::Cyan, TEXT("CAMERA SWITCH INPUT"));
	if (ADIESPlayerController* PC = Cast<ADIESPlayerController>(GetController()))
	{
		PC->RequestCameraSwitch();
	}
}

void ADIESCharacter::MoveForward(const FInputActionValue& Value)
{
	if (bIsDead) return;
	float MoveVal = Value.Get<float>();
	if (bMovementInverted) MoveVal *= -1.f;
	AddMovementInput(FVector(1.f, 0.f, 0.f), MoveVal);
}

void ADIESCharacter::MoveBackward(const FInputActionValue& Value)
{
	if (bIsDead) return;
	float MoveVal = Value.Get<float>() * -1.f;
	if (bMovementInverted) MoveVal *= -1.f;
	AddMovementInput(FVector(1.f, 0.f, 0.f), MoveVal);
}

void ADIESCharacter::MoveLeft(const FInputActionValue& Value)
{
	if (bIsDead) return;
	float MoveVal = Value.Get<float>() * -1.f;
	if (bMovementInverted) MoveVal *= -1.f;
	AddMovementInput(FVector(0.f, 1.f, 0.f), MoveVal);
}

void ADIESCharacter::MoveRight(const FInputActionValue& Value)
{
	if (bIsDead) return;
	float MoveVal = Value.Get<float>();
	if (bMovementInverted) MoveVal *= -1.f;
	AddMovementInput(FVector(0.f, 1.f, 0.f), MoveVal);
}

void ADIESCharacter::PlayerDied()
{
	if (bIsDead) return;

	// Only server should notify GameMode
	if (!HasAuthority()) return;

	bIsDead = true;

	if (ADIESGameMode* GM = Cast<ADIESGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->NotifyPlayerDied();
	}
}
