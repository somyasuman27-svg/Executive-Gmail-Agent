// Copyright (c) 2026 DIES Project. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DIESCharacter.generated.h"

class UCameraComponent;
class UInputMappingContext;
class UInputAction;
struct FInputActionValue;

UCLASS()
class D_I_E_S_API ADIESCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ADIESCharacter();

protected:
	virtual void BeginPlay() override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	/** Camera and Components */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UCameraComponent> FirstPersonCamera;

	/** Input Actions */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> MoveForwardAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> MoveBackwardAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> MoveLeftAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> MoveRightAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> JumpAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UInputAction> SwitchCameraAction;

	/** Input Functions */
	void MoveForward(const FInputActionValue& Value);
	void MoveBackward(const FInputActionValue& Value);
	void MoveLeft(const FInputActionValue& Value);
	void MoveRight(const FInputActionValue& Value);
	void HandleJump();
	void HandleSwitchCamera();

public:
	/** Mechanics State */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mechanics")
	bool bMovementInverted;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mechanics")
	bool bMovementSwapped;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Mechanics")
	bool bIsDead;

	/** Death Handling */
	UFUNCTION(BlueprintCallable, Category = "Mechanics")
	void PlayerDied();

	FORCEINLINE TObjectPtr<UCameraComponent> GetFirstPersonCamera() const { return FirstPersonCamera; }
};
